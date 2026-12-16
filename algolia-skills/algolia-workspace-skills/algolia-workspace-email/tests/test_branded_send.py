"""Tests for branded_send.

Contract after the 2026-10-05 decision to drop the header logo (Gmail distorted it however it was
embedded):
  1. The shell and every built email contain NO image and no cid: reference.
  2. The draft Gmail creates is final: exactly one gws call, no read-back, re-wrap, re-create or delete.
  3. If Gmail does not create the draft, the run fails loudly instead of indexing into an empty result.
  4. The old logo-injection path stays gone (guard against it creeping back).

Uses a scripted stand-in for gws: no network, no real drafts.
"""
import argparse
import importlib.util
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), "scripts", "branded_send.py")

spec = importlib.util.spec_from_file_location("branded_send", SCRIPT)
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)


class FakeGws:
    """Records every gws_json() call; replies like Gmail's draft-create, or fails on request."""

    def __init__(self, ok=True):
        self.ok, self.calls = ok, []

    def __call__(self, args):
        if "metadata" in " ".join(args) or "sendAs" in args:  # recipient lookup for reply-all, not a draft call
            return ({"payload": {"headers": [{"name": "From", "value": "x@ext.com"}, {"name": "To", "value": "me@company.example"}]}}
                    if "metadata" in " ".join(args) else {"sendAs": [{"sendAsEmail": "me@company.example"}]}), ""
        self.calls.append(list(args))
        if not self.ok:
            return {}, "boom"
        return {"id": "D1", "message": {"threadId": "T1"}}, ""


def _ns(**kw):
    base = dict(message_id="M1", to="a@b.com", cc=None, subject="S")
    base.update(kw)
    return argparse.Namespace(**base)


def test_shell_has_no_image_or_cid():
    shell = open(bs.SHELL).read()
    assert "<img" not in shell
    assert "cid:" not in shell


def test_built_email_has_no_image_and_keeps_body_and_signature(monkeypatch):
    monkeypatch.setattr(bs, "signature_html", lambda: "<p>SIG</p>")
    html = bs.build_html("<p>hello</p>", "preview line")
    assert "<img" not in html and "cid:" not in html
    assert "<p>hello</p>" in html and "<p>SIG</p>" in html and "preview line" in html
    assert "{{" not in html  # every slot filled


def test_draft_is_created_once_and_left_alone(monkeypatch, tmp_path, capsys):
    fake = FakeGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    monkeypatch.setattr(bs, "signature_html", lambda: "<p>SIG</p>")
    monkeypatch.setattr(bs, "render_proof", lambda html: "/tmp/proof.png")
    body = tmp_path / "body.html"
    body.write_text("<p>hi</p><p>Arijit</p>")
    monkeypatch.setattr(sys, "argv", ["branded_send.py", "reply-all", "--message-id", "M1", "--body-file", str(body)])
    monkeypatch.setattr(bs, "CONFIG_PATH", str(tmp_path / "none.json"))  # no per-user override: bundled profile
    bs.main()
    assert len(fake.calls) == 1, f"expected a single gws call, got {fake.calls}"
    assert "+reply-all" in fake.calls[0] and "--draft" in fake.calls[0] and "--html" in fake.calls[0]
    assert "--attach" not in fake.calls[0]
    out = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert out["draft_id"] == "D1" and out["thread_id"] == "T1" and out["sent"] is False
    assert out["voice_lint"] == "passed" and out["voice_profile"].endswith("voice-profile.arijit.json")


def test_cc_is_passed_through_for_replies_and_sends(monkeypatch):
    fake = FakeGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    bs.make_draft("reply-all", _ns(cc="x@y.com"), "<p>x</p>")
    bs.make_draft("send", _ns(cc="x@y.com"), "<p>x</p>")
    assert all("--cc" in c and "x@y.com" in c for c in fake.calls)


@pytest.mark.parametrize("mode", ["reply-all", "reply", "send"])
def test_every_mode_only_ever_drafts(monkeypatch, mode):
    """Hard limit (Arijit): the assistant never sends email. Every compose call must carry --draft,
    including the mode named "send", which is `gws gmail +send --draft` (a new email saved as a draft)."""
    fake = FakeGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    bs.make_draft(mode, _ns(), "<p>x</p>")
    assert len(fake.calls) == 1
    assert "--draft" in fake.calls[0], f"{mode} would send instead of draft: {fake.calls[0]}"


def test_create_failure_exits_loudly(monkeypatch):
    monkeypatch.setattr(bs, "gws_json", FakeGws(ok=False))
    with pytest.raises(SystemExit) as e:
        bs.make_draft("reply-all", _ns(), "<p>x</p>")
    assert "did not create the draft" in str(e.value)


def test_logo_injection_path_stays_removed():
    for name in ("inject_inline_logo", "LOGO", "LOGO_CID", "fetch_draft_raw"):
        assert not hasattr(bs, name), f"{name} came back; the header logo was dropped on 2026-10-05"


# ---------------------------------------------------------------------------
# Voice gate: a draft is never built without the sender's voice profile, and the
# machine-checkable parts of the voice (avoid list, sign-off) are enforced.
# ---------------------------------------------------------------------------

PROFILE = {
    "registers": [{"key": "R1-external-exec"}],
    "lexical": {"avoid": ["em-dashes", "absolutely", "excited", "let's do this", "just", "I hope this finds you well"]},
    "sign_offs": {"default": "Arijit"},
}


def _write_profile(tmp_path, data):
    p = tmp_path / "profile.json"
    p.write_text(json.dumps(data))
    return str(p)


def test_clean_body_with_signoff_passes():
    assert bs.voice_lint("<p>Thanks for the quick reply. Times below.</p><p>Arijit</p>", PROFILE) == []


@pytest.mark.parametrize("phrase", ["absolutely", "Excited", "Let\u2019s do this", "I hope this finds you well", "just"])
def test_avoided_words_and_phrases_are_caught_case_and_apostrophe_insensitive(phrase):
    problems = bs.voice_lint(f"<p>We are {phrase} ready.</p><p>Arijit</p>", PROFILE)
    assert problems and any("avoid" in p.lower() for p in problems)


def test_avoid_match_is_whole_word_only():
    assert bs.voice_lint("<p>Adjust the schedule; justice and excitement are fine words.</p><p>Arijit</p>", PROFILE) == []


def test_missing_or_wrong_signoff_is_caught():
    assert any("sign" in p.lower() for p in bs.voice_lint("<p>Times below.</p>", PROFILE))
    assert any("sign" in p.lower() for p in bs.voice_lint("<p>Times below.</p><p>Best regards, Arijit</p>", PROFILE))


def test_missing_profile_fails_closed(monkeypatch, tmp_path):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"voice_profile_path": str(tmp_path / "nope.json")}))
    monkeypatch.setattr(bs, "CONFIG_PATH", str(cfg))
    with pytest.raises(SystemExit) as e:
        bs.load_voice_profile()
    assert "voice profile" in str(e.value).lower() and "nope.json" in str(e.value)


@pytest.mark.parametrize("bad", ["not json", json.dumps({"registers": []}), json.dumps({"lexical": {"avoid": []}})])
def test_malformed_profile_fails_closed(monkeypatch, tmp_path, bad):
    pf = tmp_path / "bad.json"
    pf.write_text(bad)
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"voice_profile_path": str(pf)}))
    monkeypatch.setattr(bs, "CONFIG_PATH", str(cfg))
    with pytest.raises(SystemExit) as e:
        bs.load_voice_profile()
    assert "voice profile" in str(e.value).lower()


def test_configured_profile_wins_over_bundled(monkeypatch, tmp_path):
    pf = _write_profile(tmp_path, PROFILE)
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"voice_profile_path": pf}))
    monkeypatch.setattr(bs, "CONFIG_PATH", str(cfg))
    profile, path = bs.load_voice_profile()
    assert path == pf and profile["sign_offs"]["default"] == "Arijit"


def test_bundled_profile_is_used_when_nothing_is_configured(monkeypatch, tmp_path):
    monkeypatch.setattr(bs, "CONFIG_PATH", str(tmp_path / "absent.json"))
    profile, path = bs.load_voice_profile()
    assert path.endswith("voice-profile.arijit.json") and profile["lexical"]["avoid"]


def test_main_refuses_to_draft_when_voice_lint_fails(monkeypatch, tmp_path):
    fake = FakeGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    monkeypatch.setattr(bs, "signature_html", lambda: "<p>SIG</p>")
    monkeypatch.setattr(bs, "CONFIG_PATH", str(tmp_path / "none.json"))
    body = tmp_path / "body.html"
    body.write_text("<p>Absolutely, we are excited!</p>")
    monkeypatch.setattr(sys, "argv", ["branded_send.py", "send", "--to", "a@b.com", "--subject", "S", "--body-file", str(body)])
    with pytest.raises(SystemExit) as e:
        bs.main()
    assert "voice" in str(e.value).lower()
    assert fake.calls == [], "no Gmail call may happen when the voice gate fails"


def test_preview_also_runs_the_voice_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(bs, "signature_html", lambda: "<p>SIG</p>")
    monkeypatch.setattr(bs, "CONFIG_PATH", str(tmp_path / "none.json"))
    body = tmp_path / "body.html"
    body.write_text("<p>Just checking in.</p>")
    monkeypatch.setattr(sys, "argv", ["branded_send.py", "send", "--to", "a@b.com", "--subject", "S", "--body-file", str(body), "--preview-only"])
    with pytest.raises(SystemExit):
        bs.main()


# ---------------------------------------------------------------------------
# Single-source loading: the skill is reached through symlinks (Claude Code skills-dir
# plugin, Codex link install). Every path it derives must still resolve to real files.
# ---------------------------------------------------------------------------

def test_paths_resolve_when_the_script_is_reached_through_a_symlink(tmp_path):
    real_skill = os.path.dirname(HERE)
    link_root = tmp_path / "skills"
    link_root.mkdir()
    link = link_root / "algolia-workspace-email"
    link.symlink_to(real_skill)
    spec2 = importlib.util.spec_from_file_location("bs_linked", str(link / "scripts" / "branded_send.py"))
    linked = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(linked)
    for name in ("SHELL", "BRAND_CSS", "BUNDLED_VOICE_PROFILE"):
        assert os.path.exists(getattr(linked, name)), f"{name} does not resolve through a symlink: {getattr(linked, name)}"


# ---------------------------------------------------------------------------
# reply-all keeps everyone: gws +reply-all drops the original Cc (seen 2026-10-13 on the ROC thread),
# so the script must carry the original To and Cc itself, minus the sender's own address.
# ---------------------------------------------------------------------------

class ThreadGws(FakeGws):
    def __call__(self, args):
        if "get" in args and "metadata" in " ".join(args):
            self.calls.append(list(args))
            return {"payload": {"headers": [
                {"name": "From", "value": "Mia Client <mia@customer.example>"},
                {"name": "To", "value": "Arijit Chowdhury <owner@company.example>"},
                {"name": "Cc", "value": "Pat Peer <pat@company.example>, sky@customer.example"}]}}, ""
        return super().__call__(args)


def test_reply_all_carries_original_cc_minus_self(monkeypatch):
    fake = ThreadGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    monkeypatch.setattr(bs, "my_addresses", lambda: {"owner@company.example"})
    bs.make_draft("reply-all", _ns(cc=None), "<p>x</p>")
    create = fake.calls[-1]
    cc = create[create.index("--cc") + 1]
    assert "pat@company.example" in cc and "sky@customer.example" in cc
    assert "owner@company.example" not in cc and "mia@customer.example" not in cc


def test_reply_all_merges_extra_cc_without_duplicates(monkeypatch):
    fake = ThreadGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    monkeypatch.setattr(bs, "my_addresses", lambda: {"owner@company.example"})
    bs.make_draft("reply-all", _ns(cc="pat@company.example,sid@company.example"), "<p>x</p>")
    cc = fake.calls[-1][fake.calls[-1].index("--cc") + 1].split(",")
    assert sorted(cc) == sorted(set(cc)) and "sid@company.example" in cc and "sky@customer.example" in cc


def test_plain_reply_does_not_add_cc(monkeypatch):
    fake = ThreadGws()
    monkeypatch.setattr(bs, "gws_json", fake)
    bs.make_draft("reply", _ns(cc=None), "<p>x</p>")
    assert "--cc" not in fake.calls[-1]
