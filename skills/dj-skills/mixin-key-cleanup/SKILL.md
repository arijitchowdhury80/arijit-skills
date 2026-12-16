---
name: mixin-key-cleanup
description: Analyze music in Mixed In Key and clean filenames, title, artist and release-year metadata in authorized tracks or batches, with recoverable edits and verification of audio and library links.
---

# Mixin Key Cleanup

Use Mixed In Key for analysis and supported tag/filename edits. Research the actual recording before correcting descriptive metadata. A successful run produces clean files and a matching app display, with sources and explicit unresolved cases—not a claim that every track was identified with certainty.

## Scope and safeguards

- Honor the requested track list, folder and batch size. Skill invocation does not authorize a whole-library run. Carry existing session authorization forward; don't request redundant permission for authorized edits.
- Before writes, save original files outside the active music library, a restore mapping, original tags, encoded-audio hashes and a consistent library database backup. Never overwrite earlier backups.
- Preserve folders. Do not deduplicate or delete music unless separately requested. Different encodings or remix versions are not automatically duplicates.
- Reserve **Grouping** for the user's later taxonomy. Preserve its existing values exactly and disable MIK writing energy there before analysis. Inspect actual settings; do not assume a switch's effect. Preserve other tag destinations unless a necessary adjustment is explained. Preserve ratings, play counts and custom comments.
- Use one owner of the app UI at a time. Coordinate with other active music tasks. Stop UI mutations if state indicates someone else is editing; continue independent research.

## Workflow

1. **Inventory and identify.** Inspect each exact file's format, title, artist, album, version, duration and available identifiers such as ISRC. Match to credible label/artist or distributor release sources. Distinguish recording, remix, remaster, reissue, soundtrack and compilation dates. Matching metadata and duration is not proof of audio identity. Flag material contradictions; don't silently substitute the familiar original song's credits.
2. **Plan explicit changes.** Record before/after fields with sources and confidence. Correct only supported values; retain and flag uncertain existing dates/credits. A blank year stays blank if no release year can be established. Do not invent composers, remixers or genres. Keep original-song year separately in the report when useful; do not repurpose Grouping.
3. **Analyze in Mixed In Key.** Read [MIK operations](references/mik-operations.md) before using the UI. Analyze the selected track(s), observe completion/errors, and confirm results belong to those files. Preserve existing user cue positions/names. Analysis may legitimately update key, tempo, energy and generated analysis payloads; distinguish those intended changes from metadata-only edits. If cue or Grouping protection cannot be established, pause analysis for affected files instead of overwriting them. Do not report analysis complete just because an older result exists.
4. **Clean metadata and filename.** Use Song Info for supported title/artist/album/remixer/composer and filename changes so MIK maintains its links. Write verified years and unsupported fields directly into the audio file using a format-aware tag library. Preserve audio, artwork and unrelated tags; no transcoding. Read [metadata conventions](references/metadata-conventions.md). Avoid rewriting already-correct fields. Never recreate the entire tag container from a small subset of fields.
5. **Refresh and verify.** Verify persisted file tags independently. Let MIK refresh and compare title, artist, year and resolved path with the file. A restart may refresh asynchronously; do not immediately re-analyze or remove/reimport because the first read is stale. Check library counts for unwanted duplicates. Never directly mutate MIK's database. Check encoded audio hash, artwork and user cue preservation. Report intended analysis changes separately.
6. **Review the batch.** Report tracks processed, actual analysis completions, years changed/verified/unresolved, filenames changed, metadata changes, source links, backups and failed checks. A flagged track is reviewed, not fully verified. Stop at the batch boundary when review is required. Refine this skill only for observed failures or demonstrated improvements.

## Validation and rollout

Current status: initial skill, based on a 20-track metadata pilot; the new combined analysis-and-cleanup workflow still requires validation. Run three distinct batches of five, reviewing and refining between batches. Include missing years, original/remix distinctions, messy names and available file formats. Do not automatically expand to the entire library before these runs pass and the user proceeds with rollout. A syntactically valid skill is not evidence of operational accuracy.
