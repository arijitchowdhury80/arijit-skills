# Native importer evidence and first proof

Inspected 18 October 2026: `/Applications/rekordbox 7/rekordbox.app`, bundle `com.pioneerdj.rekordboxdj`, version 7.2.14.0323. REA Mach-O evidence `ev_ef2f754779ce0483468bad39140c67aef24093c0ebdb7f2eff7a160121884923` identifies the shipped universal binary; this is artifact evidence, not execution of an importer. The REA doctor reported missing native decompilers and configuration drift. No configuration/engine repair was necessary for the documented route; no claim that the import implementation was decompiled.

## Documented route

- [Official 7.2.14 manual](https://cdn.rekordbox.com/files/20260409151936/rekordbox7.214_manual_EN.pdf), printed p103: exported USB device → playlist/folder → Import Playlist/Import Folder. Printed p255 supports FAT16/FAT32/exFAT and Mac HFS+.
- [Official recovery procedure](https://forums.pioneerdj.com/hc/en-us/articles/115005275326-How-to-recover-music-from-an-export-device): Import Playlist, Copy to the selected destination or Do not Copy; native import restores metadata, grid, memory/hot-cue data and rating. The article explicitly excludes Matching, active censor and MyTag; artwork availability is qualified. Preserve those limits even for a successful native import.
- Manual printed pp52/108: Update Collection is limited to eligible previously exported tracks. It is not the way to add this other DJ's new export.
- Manual p22: Restore Library replaces the library; it is not an additive playlist import.
- No supported official import CLI was identified in the manual/developer reference search. Private CLI existence remains unknown. Preparation can run from scripts; actual documented import uses the application UI.

## XML fallback

[Official developer reference](https://rekordbox.com/en/support/developer/) and [XML format](https://cdn.rekordbox.com/files/20200410160904/xml_format_list.pdf): ordered playlist track references, track locations, cue/loop start/end/type/number, TEMPO position/BPM/meter/beat. The published schema is older than the installed app: only A–C are explicitly documented and native extra properties are not comprehensive. The helper preserves every source beat as an anchor, an untested runtime strategy; it deliberately does not claim conversion of cue color/active-loop/fraction/opaque data. Original binary metadata and decoded records remain the fidelity reference.

## Selected 45-track proof

Source `/Volumes/Data/Dropbox/Music/MUSIC TO REVIEWWW/Dj Indiana/To Process/Punjabi Party Anthems to end your night` contains playlist `Punjabi/Bolly Party Anthem 2024`: 45 tracks, 160 hot-cue points, 166 hot loops, 11 memory cues, 22,409 beat records. Slots A–H are used. All 246 original file hashes were unchanged; 245 files from the two export subdirectories were staged byte-identically. Source database size differs from actual media for three songs; no cue/loop endpoint exceeded actual probed duration, but this does not prove timelines identical. Current active Rekordbox paths had no exact source-path collisions; filename candidates exist and are not confirmed identities.

Preparation outputs and full research evidence: `/Volumes/Data/Dropbox/AI-Development/Personal/DJ-aRRIe/research/rekordbox-import-study/`. Temporary decoder/staging roots were under `/tmp/dj-arrie-rekordbox-import/`; rebuild if they are gone. Do not import paths to temporary audio as permanent media.

Runtime attempt: the computer-use interface reported the Mac locked. A temporary `hdiutil create` ExFAT sparse image attempt returned `Operation not permitted` and created no image. Therefore no device-recognition, import-dialog, imported playlist, post-import cue/grid or ejected-media acceptance has occurred. Use a designated compatible USB device or a separately verified image mechanism; do not retry device formatting or erase an existing drive.

Acceptance is source versus imported read-back, not merely existence of the playlist: 45 entries in order; resolved permanent audio; all 337 cue/loop definitions (type, bank/slot, start/end and modern attributes); all grid timing/phase data; no unapproved changes to pre-existing tracks. If the app transforms precision, report measured deltas. Successful native import still does not promise the unsupported properties excluded by vendor documentation.
