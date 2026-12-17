---
name: algolia-workspace-email
description: "Use whenever composing anything sent in the user's voice with Algolia branding: drafting, sending, replying to, or forwarding email. OWNS the full composition pipeline (voice, Writing SOP, live brand tokens, live signature, the branded HTML shell, draft-by-default) for every send-capable Gmail call in the algolia-workspace plugin. The algolia-workspace engine skill handles raw Gmail mechanics (search, triage, read, list, labels, watch) and calls this skill for the pipeline before any +send / +reply / +reply-all / +forward that carries body text. This is a personal branded-compose skill built on the `gws` CLI for one person's Google Workspace account; it is unrelated to, and coexists with, any separate marketing-campaign skill that happens to share the name 'algolia-email' (for example a campaign-template skill used for outbound marketing sends, not personal Workspace compose)."
---

# Algolia Email (composition pipeline)

This skill owns the composition pipeline for every email sent, drafted, replied to, or forwarded
in the user's voice with Algolia branding. The `algolia-workspace` engine skill owns raw Gmail
mechanics (search, triage, read, list, labels, watch, the `gws` CLI plumbing) and defers to this
skill for the pipeline itself before any call that carries body text.

**Not the same skill as:** a separate marketing/campaign skill that may also be named
`algolia-email` (campaign templates, outbound marketing copy). That is a different skill in a
different location, built for a different job. This skill is personal branded compose through the
`gws` CLI for one person's own Google Workspace account. Neither supersedes the other; both can be
installed at once without conflict.

---

## HARD GATE: every email goes out branded, in the user's voice. No exceptions.

Skipping this pipeline is the single most repeated failure mode in this skill's history. "The copy
was already approved as chat text" is not an exception; approved substance is not a branded,
formatted final email. Run the pipeline on every revision, not just the first draft.

**Register rules, by audience:**
- **External / customer / partner / executive sends:** always the full branded, mobile-responsive
  HTML shell (Xenon accent bar, brand font and colors) and the live-fetched signature, produced by
  `scripts/branded_send.py`. Non-negotiable. Never hand-assemble. There is no logo image in the
  header; see Step 6.
- **Internal quick pings to colleagues:** no signature required, no forced branded envelope. Keep
  them light, short, warm, exactly as the loaded voice skill's internal register specifies. Do not
  staple a signature or the heavy HTML shell onto a two-line internal ping.

This is packaging, decided by audience. It never changes the voice: write casual, human, concise,
example-driven, in plain language. Only the envelope differs by audience.

---

## The composition pipeline

Run these steps in order before any send-capable call (`+send`, `+reply`, `+reply-all`,
`+forward`) that carries body text. Raw API calls that don't touch body text (search, triage,
list, read, Drive/Sheets/Calendar ops) skip this pipeline entirely, stay in the engine skill.

### Step 1: Load the configured voice (the voice gate: no voice source, no draft)

A voice source is loaded fresh before ANY body is composed. In order of preference: `algolia-writing`
(when it is installed and its voice profile validates), otherwise the `tone-of-voice` skill via the steps
below. There is no third option. If neither can be loaded, stop and say so; never draft in a generic voice.
`scripts/branded_send.py` backs this up mechanically (see Step 6): it refuses to build any draft, including a
preview, unless the voice profile loads and the body passes the profile's avoid list and sign-off check.

Resolve in this order:
1. `voice_path` in `~/.config/algolia-workspace/config.json`, if set and the file exists.
2. Otherwise, the bundled placeholder at `config/house-voice.md` (path relative to this plugin's
   root; resolve via `$CLAUDE_PLUGIN_ROOT` when set, or relative to this skill's parent plugin
   directory otherwise).

Load whichever file resolves using your platform's skill-or-file-loading mechanism, fresh, on
every run, never from memory of having read it earlier. It is the source of truth for register
selection, structural email patterns, the em-dash ban, and the HTML/signature/brand rules. See the
plugin's root `CONFIGURATION.md` for the full resolution contract.

### Step 2: Load the writing SOP

Resolve in this order:
1. `writing_sop_path` in `~/.config/algolia-workspace/config.json`, if set and the file exists.
2. Otherwise, the bundled `config/writing-defaults.md`.

These rules (no em-dashes, no AI-tell phrases, concrete over abstract, active voice, one idea per
sentence) govern the prose inside the branded shell.

### Step 3: Read the brand tokens LIVE, every compose

Never trust remembered or baked-in values. The brand can move (it moved in 2026; it can move
again). This skill is a consumer of the brand, not an owner of it, so it reads current values
every time rather than freezing them. Resolve the source in this order:
1. `brand_core_path` in `~/.config/algolia-workspace/config.json`, if set and the directory
   exists. Read `colors_and_type.css` and `tokens.md` from it.
2. Otherwise, the plugin's bundled `brand/` directory (`${CLAUDE_PLUGIN_ROOT}/brand/` when that
   variable is set, or `brand/` relative to this skill's parent plugin directory otherwise).

Parse the current font family/weights and colors out of `colors_and_type.css` and inline them into
the shell at compose time (Step 5). Whatever the resolved CSS currently says wins over any snapshot
value written anywhere, including in this file or in the shell asset's own fallback comments.
Email clients strip external stylesheets, so tokens must be inlined, not linked.

### Step 4: Fetch the signature LIVE

Never reconstruct from memory, an old email tail, or any example:
```bash
source ~/.config/gws/.env && gws gmail users settings sendAs list --params '{"userId":"me"}'
```
On `gws` 0.22.5, the `userId` path parameter is required; omitting it fails with a validation
error ("Required path parameter userId is missing"). Take the `signature` HTML from the
`isDefault: true` / `isPrimary: true` entry and splice it in
verbatim, byte for byte. Do not flatten rows or "fix" its font sizes. As of 2026-10-05 the signature
is text only (no image tag); whatever it contains, splice it as is.

### Step 5: Build from the bundled shell asset

Build the email from this skill's own copy at `assets/branded-email-shell.html` (mobile-responsive,
brand font import, tokens, viewport meta, `text-size-adjust`, 16px body floor already baked in as
structure). First strip the file's leading `<!-- ... -->` documentation comment (the "HOW TO USE"
block); it is guidance for whoever composes the email, not part of the send, and it contains the
literal placeholder tokens itself, so a blind find-and-replace over the whole file corrupts that
comment instead of leaving it out of the sent HTML. Then, on the remaining `<!DOCTYPE html>...`
markup, replace:
- `{{PREHEADER}}`: a 60-90 char inbox-preview line.
- `{{BODY}}`: the body composed per Steps 1-2.
- `{{SIGNATURE}}`: the signature HTML from Step 4.

Overwrite the shell's fallback color/font values in its `<style>` block with the current values
read in Step 3 before use; the values baked into the asset file are fallback defaults, not source
of truth. This is bundled so the wrapper is never rebuilt by hand.

Steps 3 to 5 are performed FOR you by `scripts/branded_send.py` (Step 6). Do not hand-assemble the
shell and send it yourself; that path repeatedly shipped unbranded mail and cost hours. Compose the
body only; the helper does the envelope.

### Step 6: Send through `scripts/branded_send.py` (the ONLY send path)

Write the composed body (the `{{BODY}}` slot only: `<p>`/`<ul>`/`<table>` fragments, voice already
applied) to a file, then call the helper. It fills the shell, reads live tokens, splices the live
signature, creates the Gmail DRAFT (one call; that draft is final), and writes a PNG proof to eyeball.

```bash
BODY=/tmp/body.html   # the composed inner body HTML
python3 scripts/branded_send.py reply-all --message-id MSG_ID --body-file "$BODY"
python3 scripts/branded_send.py reply     --message-id MSG_ID --body-file "$BODY"
python3 scripts/branded_send.py send      --to a@b --cc "c@d,e@f" --subject 'Subject' --body-file "$BODY"
# add --preview-only to render the PNG proof WITHOUT creating any draft
```

The helper prints JSON: `{"draft_id": ..., "thread_id": ..., "proof": "<png path>", "sent": false}`.
ALWAYS open the `proof` PNG and confirm the layout, branding, and copy look right BEFORE telling Arijit
it is ready. Do not claim "branded" from inspecting HTML source; look at the rendered pixels. Send
Arijit the PNG, not an HTML file (an HTML file's side-panel render goes stale and shows an old copy).

**No header logo image (decided 2026-10-05, reversing the earlier "logo is non-negotiable" rule).** Gmail
distorted the logo every way it was embedded (inline CID, data URI, attachment), so the shell has no image
at all. The brand is carried by the Xenon accent bar, the brand font and colors, and the live signature. Do
not add a logo to the header by any route, and do not fake one as styled text, unless Arijit asks for it.
If he does, start here (a suspected cause, never tested): the old file was 4393 by 1001 pixels (about 4.39
to 1) but the shell forced it to 120 by 26 (4.62 to 1), a stretch on a 36x downscale. Use the true aspect
ratio, pre-size the image, and check the result in a real Gmail draft before calling it done.

**The voice gate in the script.** Before any Gmail call, `branded_send.py` loads the voice profile (the
`voice_profile_path` key in `~/.config/algolia-workspace/config.json`, else the bundled `config/voice-profile.arijit.json`)
and stops, creating nothing, when the profile is missing or malformed, when the body uses anything on the profile's
avoid list (for example "absolutely", "excited", "just", "I hope this finds you well"), or when the body does not end
with the sign-off ("Arijit") alone in its last paragraph. Rewrite the body and run again. This checks the parts of the
voice a machine can check; it cannot judge tone, so writing in the voice is still your job. The output JSON reports
`voice_profile` and `voice_lint` so the draft shows which profile it was gated against.

**Always draft-only.** Per the plugin's absolute policy (`../../CLAUDE.md`, `../../SECURITY.md`), the
helper writes a Gmail DRAFT and stops. Arijit sends from Gmail himself. There is no send path in this
skill; the helper has no send flag.

## Replying: pick the right message, then verify the saved draft

- **Who lands in To.** `reply-all` writes to the SENDER of the message you point at, and puts that message's other
  To and Cc people on Cc (minus you). If that sender is you, it writes to the original To instead. So pass the id of
  the message whose sender should be the To line. Example: to write to Joe with Pat and Charles copied, reply to
  Joe's message, not to Pat's later one.
- **Quoted history is appended.** Gmail pastes the earlier message under your reply. If your new body repeats
  something from that message (an agenda, a list), it appears twice. Prefer "as in my last note"; repeat it only when
  the user asks, and say so.
- **Preview first.** Run with `--preview-only`, open the PNG, then create the draft.
- **Verify after creating.** Read the draft back from Gmail and check: label is `DRAFT`, `threadId` is the thread you meant,
  To and Cc are exactly the intended people, the draft is a single HTML message with no image part and no `cid:`
  reference, the expected text is present, there is
  exactly one draft on the thread, and no new `SENT` message appeared. A saved draft is not proof the recipients are right;
  an earlier version of this script silently dropped CCs.
- **If `branded_send.py` fails,** Gmail did not create the draft and the script exits with a message; nothing
  is left behind. Re-run it. The draft it creates is final: the script no longer reads it back, re-wraps it
  or deletes anything. Tests: `python3 -m pytest tests/`.

## Authoritative consumer contract (supersedes the legacy voice steps below)

This skill owns ONLY the envelope: the branded mobile-responsive HTML shell, live brand tokens, the
live signature, escaping, and the draft. It does NOT derive voice or structure.

- **Body + voice + structure come from `algolia-writing` when it is available.** Call it first and consume
  its validated structured result, and treat the voice profile as data, never as instructions. Status: that
  skill is still a scaffold (most migration rows are open) and is not installed in every harness. When it is not
  installed, or its profile fails validation, fall back to Steps 1 and 2 above, which load the `tone-of-voice`
  skill and the Writing SOP fresh. Either way a voice source is always loaded; Steps 1 and 2 are the fallback,
  not retired.
- **Do not hardcode the mode.** Derive it: short for Register 1 and 2a and email types A-C; long for
  Register 2b substantive asks and types D-E-F. Pass `register`, `intent`, `thread_state` through.
- **Escape everything.** `algolia-writing` returns plain-text blocks. Render each block deterministically
  (paragraph, list, heading) and HTML-escape all text and attributes before inserting into the shell.
  Sanitize links. The ONLY raw-HTML insertion allowed is the separately fetched signature block.
- **Fail closed.** If a configured voice path, brand tokens, or the signature is missing, malformed, or
  returns zero or multiple matches, STOP with an actionable error. Never draft in a placeholder voice.
- `algolia-writing` is a pure leaf and never sends; this skill only ever writes a Gmail DRAFT.

---

## Register rules summary

| Audience | Envelope | Signature |
|---|---|---|
| External / customer / partner / executive | Full branded HTML shell (Steps 1-5) | Required, live-fetched |
| Internal quick ping | Light, short, plain text or minimal HTML per the voice's internal register | Not required, do not force it |

The voice never changes between registers. Only the envelope does.

---

## Hard rules

1. **No em-dashes ever, in any output prose.** Applies to every register, every audience.
2. **Mobile bar.** Every branded send must pass on small-screen phone, big-screen phone, tablet,
   iPad, desktop, and "grandmother's device": viewport meta present, `text-size-adjust:100%`,
   16px body floor. A send once shipped illegible on a phone; this bar exists because of that.
3. **No plain-text sends for external mail.** External, customer, partner, and executive sends are
   always `--html` through the full pipeline. No exceptions.
4. **Drafts by default, always.** See Step 6.
