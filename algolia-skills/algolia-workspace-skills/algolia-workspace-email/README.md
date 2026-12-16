# algolia-email

## Purpose

Owns the composition pipeline for every email sent, drafted, replied to, or forwarded in the
user's voice with Algolia branding. The `algolia-workspace` engine skill owns raw Gmail mechanics
(search, triage, read, list, labels, watch) and defers to this skill for the pipeline itself
before any `+send` / `+reply` / `+reply-all` / `+forward` call that carries body text.

Not related to a separate marketing/campaign skill that may also be named `algolia-email`
elsewhere on the system. This skill is personal branded compose through the `gws` CLI for one
person's own Google Workspace account; a marketing-campaign skill with the same name is a
different tool for a different job, and neither supersedes the other.

## Pipeline summary

1. Load the configured voice (`voice_path` in config, else the bundled house-voice placeholder).
2. Load the writing SOP (`writing_sop_path` in config, else the bundled writing defaults).
3. Read the brand tokens live from `brand_core_path` (or the bundled `brand/` directory) on every
   compose, never from memory or a frozen value.
4. Fetch the sender's signature live with
   `gws gmail users settings sendAs list --params '{"userId":"me"}'`, spliced verbatim.
5. Build the final HTML from this skill's own `assets/branded-email-shell.html`, replacing
   `{{PREHEADER}}`, `{{BODY}}`, `{{SIGNATURE}}`.
6. Send with `--html`, always `--draft` by default; drop `--draft` only on fresh, explicit,
   per-message approval.

External, customer, partner, and executive sends always get the full branded shell and live
signature. Internal quick pings stay light: no signature, no heavy shell. The voice is identical
across both; only the envelope changes.

## Config touchpoints

All resolved from `~/.config/algolia-workspace/config.json` (optional; every key optional), falling
back to this plugin's bundled defaults when unset:

- `voice_path`, `writing_sop_path`, `brand_core_path`: see the plugin's root `CONFIGURATION.md`
  and `algolia-workspace/config/README.md` for the full resolution contract.
- The signature is never read from config; it is always fetched live via `gws`.

## Files

- `SKILL.md`: the full pipeline, register rules, and hard rules.
- `assets/branded-email-shell.html`: the ONE copy of the branded HTML shell for the whole plugin.
  An engine-skill duplicate used to exist and had already drifted (it still told the reader to send
  with `+send` and carried an old divider rule), so it was removed. Do not add another copy; edit
  this file and every branded send picks it up.
