---
name: rekordbox-device-import
description: Prepare and verify importing a Rekordbox device-export folder containing Contents and PIONEER into the desktop collection, preserving playlist order and DJ metadata. Use for DJ export ingestion, not playlist popularity analysis or audio downloading.
---

# Rekordbox device import

Prefer the application's **Devices → playlist → Import Playlist** route for native cue/loop/grid preservation. A nested `Contents` + `PIONEER` folder is an export payload, not automatically a recognised device. Keep both directories at the root of a new, dedicated supported USB volume when using the documented native route. Never merge its `PIONEER` into an existing device library.

Read [native workflow and evidence](references/native-workflow.md) for installed-version findings, XML limits, duplicate handling and the acceptance check. The present state is **preparation tested; actual app import not yet tested**. Neither a generated XML nor decoded files prove a successful import.

## Prepare one export

1. Resolve the supplied folder and installed app version. Treat this as a third-party export; source audio/database/analysis files stay unchanged. Choose a new output outside the export. Hash the original files.
2. Decode the traditional `PIONEER/rekordbox/export.pdb` and linked analysis files with the helper. It preserves opaque native metadata and source locators, verifies order/cues/beats against raw bytes, and stops on missing referenced audio. It supports the traditional export format, not encrypted OneLibrary-only inputs.

   ```sh
   node scripts/decode-export.cjs SOURCE_ROOT NEW_DECODED_OUTPUT PARSER_MODULE_DIRECTORY
   ```

   The tested parser is `rekordbox-parser@0.1.2` from npm. Reuse a verified installation, or install it into a task-specific temporary prefix. Pass its module directory explicitly; do not depend on an old temporary installation silently.
3. Run preparation. `--current-tracks` accepts a current active `djmdContent` JSONL extraction for exact-path and filename collision review. This helper never writes the application library.

   ```sh
   python3 scripts/prepare-import.py --decoded DECODED_OUTPUT/extracted-playlist.json \
       --output NEW_PLAN_OUTPUT --current-tracks CURRENT_TRACKS_JSONL \
       --stage-root NEW_DEVICE_PAYLOAD_DIRECTORY
   ```

   The optional staging directory must not already contain `Contents` or `PIONEER`; the script verifies byte-identical copies. It does not format a drive or create a recognised device. Omitting `--stage-root` prepares the plan without duplicating audio. `ffprobe`, when available, checks cue positions against measured duration.
4. Review source warnings and the prepared plan. Same filename/title is not proof of the same audio. There can be existing-track conflicts even with zero exact-path matches. Keep the selected playlist, permanent audio destination and conflict behaviour concrete before a live import. A user instruction to investigate does not itself request an unattended import into their live collection.

## Import through the app

Use the provided computer-use interface for app actions. If the Mac is locked, ask for manual unlock and continue file-only preparation; do not bypass the lock. If the new volume is not recognised, report that rather than pretending a directory is a device. A virtual image is an optional runtime experiment, not an established substitute for USB.

In the documented native route, locate the export playlist under Devices, choose **Import Playlist**, and inspect the audio-copy prompt. **Copy** goes to the agreed permanent music destination; **Do not Copy** leaves media dependent on the mounted export. Do not import with temporary-volume references and claim permanent availability. Do not use Restore Library or write the live SQLCipher database as a shortcut. Do not substitute Update Collection for importing another DJ's export.

Stop on a metadata/duplicate replacement prompt unless the user's conflict choice is established. Do not silently replace existing cues, analyse over imported grids, or import all other playlists. Restrict the proof to the selected playlist.

## Verify and report

Distinguish **PREPARED**, **IMPORTED**, and **VERIFIED**. Read back the new playlist and source-backed track identities in stored order; check all cue/loop slots, endpoints, comments, colors and beatgrids against the original decoded evidence. Confirm media resolves at permanent paths after the staging device is ejected. Record changed/pre-existing tracks and duplicates. Unknown/unsupported properties remain explicit; no “all metadata preserved” claim without comparison.

The generated XML is an explicitly limited fallback candidate. It round-trips its own ordered references, cue times/slot numbers and beat records, but modern cue-color/active-loop details and the installed app's handling of slots D–H and dense TEMPO anchors are unverified. Do not present it as equivalent to native device import.
