# Demonstrated native marker control — 2026-09-09

The user explicitly authorized native mouse control. Shell helpers run beneath `/Applications/ChatGPT.app` on this machine; its Accessibility permission was initially off although Codex Computer Use was enabled. The user enabled ChatGPT.app. `AXIsProcessTrusted()` then returned true. Check current process ancestry and permission rather than assuming the app name on another machine. Do not change security permissions without required authorization.

## Working interaction

1. Activate DJ.Studio with `osascript -e 'tell application id "dj.studio.app" to activate'`. A CUA Raise action and a short-lived NSRunningApplication activate call did not reliably make it the foreground app. Read current screenshot, zoom, and window bounds.
2. Compile `scripts/native_mouse.swift` into a temporary executable. `inspect` reports Accessibility trust and DJ.Studio window bounds; `move x y` hovers without clicking; `x1 y1 x2 y2 duration` performs a paced native left-button drag. Coordinates are global screen points.
3. Map the latest screenshot to window bounds. In the observed view, screenshot 960×768 represented a 1200×959 window at (0,51), so x was multiplied by 1.25 and y approximately multiplied by 1.25 then offset by 51. Recompute when display/window/screenshot dimensions change. CUA's drawn pointer can be stale for native movements; use the actual toolbar response as evidence.
4. Hover over a beat line in the waveform. Its small `<>` handle appears in the track header. Click that handle once, without reactivating DJ.Studio, to expand the seven-tool editor. The `<>` handle itself is **Adjust Beat Width**; dragging it changes one beat and its neighbor and is not a whole-grid adjustment.
5. In the expanded editor, identify controls by their visible icon or tooltip. **Adjust Full Grid is the third control, shown as four vertical lines.** Drag that confirmed control for whole-grid movement. Never infer the control from an old coordinate: require the expanded toolbar, exact tool confirmation, unchanged window bounds, and foreground DJ.Studio. Use `native_click_preserving_hover` followed by `native_drag_preserving_toolbar` so neither step reactivates and collapses the ephemeral UI.
6. Inspect all source-marker times read-only against the pre-action snapshot. Whole-grid movement must produce equal offsets with unchanged intervals. Individual adjustment must affect only intended markers and preserve ordering. Undo unwanted test edits and compare the complete restored grid.

DJ.Studio saves versions of one named mix under new internal project UUIDs. A save/reopen check must resolve the project's `metaKey`, select the newest valid entry in `projects-meta-table/.../versions`, and then inspect that version's project, mix-data and structure records. Re-reading the UUID observed before Save is historical evidence and cannot prove persistence. Record both requested and resolved UUIDs.

## Measured results on Shadher Lau

AI selected in DJ.Studio, then a 20-global-point rightward full-grid drag over 1.2 seconds at the observed zoom moved **all 819 markers +18.449756324 ms**, with interval differences below 3e-11 ms. This is an actual marker-position edit, not BPM entry.

A subsequent 10-point rightward Adjust Beat Width drag moved **only marker index 23 by +9.224878162 ms**. Marker ordering remained valid. That local experiment was undone, and the full-grid corrected state was verified exactly.

Eight 10-second windows beginning 5, 30, 55, 80, 105, 130, 160, and 185 seconds compared the corrected source grid to two independent source beat estimates. Maximum observed absolute discrepancy was 29.75 ms. These are reference estimates, not universal proof of musical/downbeat correctness.

AI and AI Flex both changed marker timing through their actual buttons. Selecting AI also reduced the arrangement from 6:17 to 3:22 while the source retains a long silent tail. Check arrangement content/duration before exporting. This test did not complete a new source replacement or establish arbitrary variable-tempo repair.

Evidence: workspace `Knowledge/dj-studio/batches/bengali/analysis/shadher-native-*-grid.json`, `shadher-native-*-delta.json`, `shadher-native-individual-test.json`, and `shadher-native-final-source-check.json`.

Subsequent actual metronome check: 127 clicks captured, nine complete waveform-envelope-matched windows across early, middle and late music. Envelope correlations 0.93–0.984. Independent click-free beat references show mostly close agreement, with isolated model outliers retained in `shadher-corrected-envelope-validation.json`. Do not label these sampled measurements an all-beats certification.
