#!/usr/bin/env python3
"""
branded_send.py - the single send path for the algolia-workspace-email skill.

Guarantees every outbound mail ships in the branded shell, and draft-only (never a real send). It
exists because hand-assembling the shell repeatedly shipped unbranded or broken mail.

There is NO header logo image. Gmail distorted it however it was embedded (inline CID, data URI,
attachment), so it was dropped on 2026-10-05. The brand is the Xenon accent bar, the brand font and
colors, and the live signature.

What it does, every time:
  0. VOICE GATE (before anything else, also for --preview-only): loads the sender's voice profile (config key
     voice_profile_path, else the bundled profile) and stops if it is missing or malformed; then checks the body
     against the profile's avoid list and sign-off and stops on any miss. No Gmail call happens before this passes.
     This is a mechanical backstop for the voice, not a substitute for writing the body in it.
  1. Loads the bundled shell (assets/branded-email-shell.html), strips its HOW-TO comment.
  2. Overwrites the shell's fallback color/font with the LIVE brand tokens (brand/colors_and_type.css).
  3. Fetches the signature LIVE (gws sendAs list, isDefault/isPrimary) and splices it verbatim.
  4. Fills {{PREHEADER}} {{BODY}} {{SIGNATURE}}.
  5. Creates the Gmail DRAFT via the gws helper verb (+reply-all / +reply / +send), --html --draft,
     NO --attach. For threaded replies this also carries the quoted history automatically. That draft
     is final: nothing is read back, re-wrapped, re-created or deleted afterwards.
  6. Renders a PNG proof (headless Chrome) for a human to eyeball. Prints draft id + proof path.

Draft-only, absolute (plugin CLAUDE.md / SECURITY.md). This script never sends.

Usage:
  branded_send.py reply-all --message-id <ID> --body-file body.html [--preheader "..."]
  branded_send.py reply     --message-id <ID> --body-file body.html [--preheader "..."]
  branded_send.py send      --to a@b [--cc "c@d,e@f"] --subject "S" --body-file body.html [--preheader "..."]
  ... add --preview-only to build + render the PNG WITHOUT touching Gmail (no draft created).

--body-file is the composed inner body HTML (the {{BODY}} slot): <p>/<ul>/<table> fragments,
voice + structure already applied per the skill pipeline. No <html>/<head>/<body> wrapper.
"""
import argparse, html as htmllib, json, os, re, subprocess, sys
from email.utils import getaddresses

HERE   = os.path.dirname(os.path.realpath(__file__))  # realpath: the skill is reached through symlinks (skills-dir plugin, Codex link install)
SKILL  = os.path.dirname(HERE)
SHELL  = os.path.join(SKILL, "assets", "branded-email-shell.html")
# brand css: skills/<this>/ -> up to algolia-workspace/, then brand/
BRAND_CSS = os.path.normpath(os.path.join(SKILL, "..", "..", "brand", "colors_and_type.css"))
# voice: the per-user config may point at a profile; otherwise the bundled one is used.
CONFIG_PATH = os.path.expanduser("~/.config/algolia-workspace/config.json")
BUNDLED_VOICE_PROFILE = os.path.normpath(os.path.join(SKILL, "..", "..", "config", "voice-profile.arijit.json"))

def run(args, inp=None):
    r = subprocess.run(args, capture_output=True, text=True, input=inp)
    return r.stdout, r.stderr, r.returncode

def gws_json(args):
    out, err, _ = run(["gws"] + args)
    lines = [l for l in out.splitlines() if not l.lstrip().startswith("Using keyring")]
    txt = "\n".join(lines)
    a = txt.find("{")
    if a < 0:
        return {}, err  # empty/non-json response (e.g. drafts delete returns nothing)
    txt = txt[a:]
    e = txt.rfind("}")
    if e != -1:
        txt = txt[:e+1]
    return json.loads(txt), err

def load_voice_profile():
    """Return (profile, path) for the sender's voice profile, or stop. Fail closed: a draft is never built
    without a readable, well-formed voice profile, so there is no silent fallback to a generic voice."""
    path = BUNDLED_VOICE_PROFILE
    try:
        cfg = json.load(open(CONFIG_PATH))
        if cfg.get("voice_profile_path"):
            path = os.path.expanduser(cfg["voice_profile_path"])
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        sys.exit(f"[branded_send] FAIL: cannot read {CONFIG_PATH} ({e}). Fix it or remove it; no draft without a voice profile.")
    try:
        profile = json.load(open(path))
    except FileNotFoundError:
        sys.exit(f"[branded_send] FAIL: voice profile not found at {path}. Set voice_profile_path in {CONFIG_PATH}. No draft without a voice profile.")
    except (OSError, ValueError) as e:
        sys.exit(f"[branded_send] FAIL: voice profile at {path} is unreadable or not valid JSON ({e}). No draft without a voice profile.")
    ok = (isinstance(profile, dict) and profile.get("registers")
          and isinstance(profile.get("lexical", {}).get("avoid"), list) and profile["lexical"]["avoid"]
          and isinstance(profile.get("sign_offs", {}).get("default"), str))
    if not ok:
        sys.exit(f"[branded_send] FAIL: voice profile at {path} is missing registers, lexical.avoid or sign_offs.default. No draft without a voice profile.")
    return profile, path

def _visible_text(fragment):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()

def voice_lint(body_html, profile):
    """Mechanical checks of the machine-checkable parts of the voice: the avoid list and the sign-off.
    Returns a list of problems (empty means pass). It cannot judge tone; it is a backstop, not the writer."""
    problems = []
    text = _visible_text(body_html).replace("\u2019", "'").lower()
    for entry in profile["lexical"]["avoid"]:
        if "dash" in entry.lower():  # em-dashes are enforced separately in build_html
            continue
        needle = entry.replace("\u2019", "'").lower()
        if re.search(r"(?<![\w])" + re.escape(needle) + r"(?![\w])", text):
            problems.append(f"uses '{entry}', which is on the voice profile's avoid list")
    paras = re.findall(r"<p\b[^>]*>(.*?)</p>", body_html, re.S | re.I)
    want = profile["sign_offs"]["default"]
    if not paras or _visible_text(paras[-1]) != want:
        problems.append(f"does not end with the sign-off '{want}' alone in its own last paragraph")
    return problems

def live_tokens():
    """Return (font_family, xenon_hex, ink_hex, body_hex, muted_hex) from the live brand css, with fallbacks."""
    font = "'Sora', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
    xenon, ink, body, muted = "#0067F7", "#000033", "#2f3447", "#5D6494"
    try:
        css = open(BRAND_CSS).read()
        m = re.search(r'--xenon-blue:\s*(#[0-9A-Fa-f]{6})', css)
        if m: xenon = m.group(1)
        m = re.search(r'--ink:\s*(#[0-9A-Fa-f]{6})', css)
        if m: ink = m.group(1)
    except FileNotFoundError:
        print(f"[branded_send] WARN: brand css not found at {BRAND_CSS}; using fallback tokens", file=sys.stderr)
    return font, xenon, ink, body, muted

def signature_html():
    d, err = gws_json(["gmail", "users", "settings", "sendAs", "list", "--params", json.dumps({"userId": "me"}), "--format", "json"])
    for e in d.get("sendAs", []):
        if e.get("isDefault") or e.get("isPrimary"):
            sig = e.get("signature", "")
            if not sig.strip():
                sys.exit("[branded_send] FAIL: primary sendAs has an empty signature. Aborting (fail closed).")
            return sig
    sys.exit("[branded_send] FAIL: no isDefault/isPrimary sendAs entry found. Aborting (fail closed).")

def build_html(body_html, preheader):
    shell = open(SHELL).read()
    # strip leading HOW-TO comment
    shell = re.sub(r'^<!--.*?-->\s*', '', shell, count=1, flags=re.DOTALL)
    font, xenon, ink, body, muted = live_tokens()
    # overwrite the fallback xenon occurrences with the live value (kept identical today, future-proof)
    shell = shell.replace("#0067F7", xenon)
    sig = signature_html()
    html = (shell
            .replace("{{PREHEADER}}", preheader or "")
            .replace("{{BODY}}", body_html)
            .replace("{{SIGNATURE}}", sig))
    emdash = "\u2014"  # em-dash codepoint; keeps this file literally em-dash-free
    if emdash in html or emdash in body_html:
        sys.exit("[branded_send] FAIL: em-dash found in body. Remove it (Hard Rule 1).")
    return html

def my_addresses():
    """The sender's own addresses (all sendAs entries), so reply-all never copies the sender."""
    d, _ = gws_json(["gmail", "users", "settings", "sendAs", "list", "--params", json.dumps({"userId": "me"}), "--format", "json"])
    return {e.get("sendAsEmail", "").lower() for e in d.get("sendAs", []) if e.get("sendAsEmail")}

def reply_all_cc(message_id, extra_cc):
    """gws +reply-all drops the original Cc (seen 2026-10-13). Rebuild it: the original To and Cc, minus the
    sender's own addresses and minus the person being replied to (they are the To), plus any extra --cc."""
    d, err = gws_json(["gmail", "users", "messages", "get", "--params",
                       json.dumps({"userId": "me", "id": message_id, "format": "metadata",
                                   "metadataHeaders": ["From", "To", "Cc"]}), "--format", "json"])
    h = {x["name"].lower(): x["value"] for x in d.get("payload", {}).get("headers", [])}
    if not h:
        sys.exit(f"[branded_send] FAIL: could not read message {message_id} to rebuild the reply-all Cc. stderr: {err[:300]}")
    me = my_addresses()
    sender = {a.lower() for _, a in getaddresses([h.get("from", "")]) if a}
    out = []
    for _, a in getaddresses([h.get("to", ""), h.get("cc", ""), extra_cc or ""]):
        a = a.strip().lower()
        if a and "@" in a and a not in me and a not in out and (a not in sender or (extra_cc and a in extra_cc.lower())):
            out.append(a)
    return ",".join(out)

def make_draft(mode, args, html):
    common = ["--body", html, "--html", "--draft", "--format", "json"]
    if mode in ("reply-all", "reply"):
        verb = "+reply-all" if mode == "reply-all" else "+reply"
        cmd = ["gmail", verb, "--message-id", args.message_id]
        cc = reply_all_cc(args.message_id, args.cc) if mode == "reply-all" else args.cc
        if cc:
            cmd += ["--cc", cc]
        d, err = gws_json(cmd + common)
    else:
        cmd = ["gmail", "+send", "--to", args.to, "--subject", args.subject]
        if args.cc:
            cmd += ["--cc", args.cc]
        d, err = gws_json(cmd + common)
    if not isinstance(d, dict) or "id" not in d:
        sys.exit(f"[branded_send] FAIL: Gmail did not create the draft. stderr: {err[:300]}")
    return d["id"], d.get("message", {}).get("threadId")

def render_proof(html):
    """Render a PNG proof of the email as built (local view only)."""
    out_dir = os.environ.get("BRANDED_SEND_OUT", "/tmp")
    hpath = os.path.join(out_dir, "branded_proof.html")
    ppath = os.path.join(out_dir, "branded_proof.png")
    open(hpath, "w").write(html)
    chrome = None
    for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
        if os.path.exists(c):
            chrome = c
            break
    if chrome:
        run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--window-size=680,1200", f"--screenshot={ppath}", f"file://{hpath}"])
        return ppath if os.path.exists(ppath) else hpath
    return hpath

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["reply-all", "reply", "send"])
    ap.add_argument("--message-id")
    ap.add_argument("--to")
    ap.add_argument("--cc")
    ap.add_argument("--subject")
    ap.add_argument("--body-file", required=True)
    ap.add_argument("--preheader", default="")
    ap.add_argument("--preview-only", action="store_true")
    a = ap.parse_args()
    if a.mode in ("reply-all", "reply") and not a.message_id:
        ap.error("--message-id is required for reply/reply-all")
    if a.mode == "send" and not (a.to and a.subject):
        ap.error("--to and --subject are required for send")

    body_html = open(a.body_file).read()
    profile, profile_path = load_voice_profile()
    problems = voice_lint(body_html, profile)
    if problems:
        sys.exit("[branded_send] FAIL: the body does not pass the voice gate (profile: " + profile_path + "):\n  - "
                 + "\n  - ".join(problems) + "\nRewrite the body in the sender's voice and run again. No draft was created.")
    html = build_html(body_html, a.preheader)

    if a.preview_only:
        proof = render_proof(html)
        print(json.dumps({"preview_only": True, "proof": proof, "voice_profile": profile_path, "voice_lint": "passed"}))
        return

    draft_id, thread_id = make_draft(a.mode, a, html)
    proof = render_proof(html)
    print(json.dumps({"draft_id": draft_id, "thread_id": thread_id, "proof": proof, "sent": False,
                      "voice_profile": profile_path, "voice_lint": "passed"}))

if __name__ == "__main__":
    main()
