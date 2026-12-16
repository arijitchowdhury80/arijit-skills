# Mixed In Key operations and observed limitations

Observed on Mixed In Key 11.2.6 for macOS; inspect the current version/UI before relying on this.

- App bundle: com.mixedinkey.application. Use available computer-use tools to operate its real UI. Read fresh accessibility state before choosing elements; never reuse indices after menus or navigation changed the tree.
- Search can match artists and other fields as well as titles. Inspect the selected row and Song Info file path to distinguish original/remix versions.
- Selecting the row then Cmd+I opens Song Info. Fields include title, artist, album, label, remix, composer, grouping, tempo, genre, filename and comment. Year was visible in the collection but not editable in Song Info or Tag Editor. Double-clicking a row or Year can load/play audio rather than edit it.
- Editing filename in Song Info and saving was verified to rename on disk and preserve the library link. Always verify actual path after saving. Cmd+I can hide the panel after save.
- Right-click a row for Re-analyze Song and Columns > Year. A menu click sometimes only selects the item; Return activated the observed selected action. Confirm the menu and resulting queue state instead of blindly repeating input.
- Inspect Settings > Tag Options before analysis. Determine which destinations MIK writes, especially Grouping and cue export. Do not assume existing values are user-authored or that re-analysis preserves them. Capture settings before changing any.
- A 20-track pilot wrote verified dates directly to files. After restart the first catalogue read was stale; after one single-track re-analysis, all other changed dates were found refreshed too. This does not prove re-analysis is necessary for refresh. Allow initialization to finish and inspect again before additional mutations.
- Existing-file import was disabled in the file picker. Do not use removal/reimport as a refresh shortcut; that may lose library identity, playlists or cues.
- Re-analysis of Bamb Aagya preserved binary cue data but reformatted its generated comment. The combined workflow must explicitly guard Grouping and custom comments; this is not yet validated for every track or format.
- Read-only database inspection can verify catalogue values. Take consistent SQLite backups via backup API; do not write Core Data tables directly. Avoid dumping bookmark blobs or binary analysis data to tool output.

Documentation consulted: https://mixedinkey.com/integration/introduction/ ; https://mixedinkey.com/wiki/how-cleaner-metadata-improves-your-djing/ ; https://mixedinkey.com/workflows/fix-missing-key-or-bpm-tags/ . Documentation describing Year as metadata is not evidence the app exposes a Year editor.
