---
name: fixing-beat-grid
description: Natural-timing DJ.Studio beatgrid preparation with fixed CLI components and fail-closed evidence checks. Variable-tempo end-to-end qualification is still pending.
---

# Fixing Beat Grid — CLI development revision 0.1.14

Before live work, read [controller qualification](references/control-qualification.md). The controller must accept a release-bound certificate proving exact-file import, native marker movement, non-silent metronome capture, save/reopen persistence and unchanged window bounds. If this gate fails, stop before touching a track.

Inputs are already analyzed by Mixed In Key. Do not rerun that analysis or silently replace key, BPM or energy.

Prefer a flexible grid that follows the source. A musically natural tempo render is allowed when justified and separately checked. Preserve pitch, complete content, silence and mapped cues; do not flatten a variable recording merely to avoid grid correction.

1. Verify source identity and recovery hash; inspect the actual DJ.Studio state.
2. Establish the musical pulse, downbeat/bar phase and fixed versus variable local spacing. BPM entry alone does not align markers.
3. For real variable tempo, evaluate AI Flex. Inspect its results, especially sparse breaks and half/double-time changes. Correct the entire-grid offset or local marker spacing only when justified by musical evidence. Preserve monotonic marker order.
4. Verify with actual DJ.Studio metronome capture across rhythmic content, tempo changes and boundaries. Keep continuous source/capture mapping; repeated chorus similarity is not proof of correct position. Resolve downbeat phase separately from beat alignment. Numerical estimates are not subjective listening.
5. Save and reopen the identified project. Verify the ordered marker sequence and source binding persist; never infer the active project solely from file modification time.
6. Master only under a released calibrated level policy. Verify no timing or pitch change, preserve cues and metadata, and check the exported audio rather than just UI gain settings.
7. Independent review and deterministic gates must pass before replacement. The corrected grid lives in DJ.Studio; an MP3 does not carry the DJ.Studio flexible grid.

Native controls and prior diagnoses are in the bundled references. Historical stabilized renders require current pitch, content, cue, mapping and sound-quality review before reuse.

## Current timing policy and founder tutorial

Read [variable grids and timing policy](references/founder-variable-grid.md). The user now permits natural-sounding timing/duration changes. This supersedes natural-only restrictions below; preserve pitch/content/cues and require actual rendered-result verification. Grid correctness remains mandatory.

## Failure loop

Initial attempt plus at most two documented corrective attempts per stage. Every retry must name a concrete failure and different correction. Accepted stages remain locked unless evidence is invalidated. Unresolved passages stay unresolved; never lower criteria to force success.

Patch development resources, add a regression case, test a different applicable track, independently review, then seal a new release. Active runs pin a release and cannot silently change it.

For multi-track validation, complete a bounded cycle before revisiting a source: classify; apply Fixed, AI, or AI Flex; inspect planned sections; run short actual-metronome checks; correct only supported failures; save; return Home; reopen the exact saved project; compare the marker hash; record; advance to a different track. A failure must produce a named patch, a regression check, and a different-track forward test. Do not use one source as an open-ended control experiment.

If AI Flex creates an unsupported half/double marker-density switch inside a continuous pulse, compare ordinary AI immediately. The marker-toolbar Adjust BPM dialog is a whole-track BPM control, not a local tempo anchor. Undo and hash-verify after an exploratory edit. Do not open manual controls merely to prove that a manual edit occurred.

Separate true tempo movement from pulse-octave consistency. A source moving from about 85 to 95 BPM is variable; a grid showing about 170 early and 95 late has also switched from double-time to single-time representation. AI Flex remains the first candidate for the real timing movement, but neither AI mode passes until one musical pulse octave is used through the change. If both modes switch octave, require a bounded manual pulse-density repair; do not flatten the real tempo curve or call typed BPM a repair.

## Current qualification boundary

CLI inventory, persistence, native preflight and evidence validators are independently testable components. Their existence does not prove full song preparation. Live flexible-grid correction, reopen persistence, metronome coverage and mastering must all be qualified before enabling unattended delivery. Never report pending qualification as complete.

For import-only work while the owner uses other apps, read [background import control](references/background-import.md). The local Electron file-input method avoids the native Finder sheet and shared foreground mouse/keyboard. If DJ.Studio is frontmost at startup, the fixed controller handoff to `com.openai.codex` is allowed only after it verifies the new frontmost bundle; an unrelated app is left alone. Bengali 39, fresh 200/500-file Terra regressions, a five-source WIP forward test, and a five-source startup-handoff smoke test now qualify the current import/health component; grid movement, metronome clicks and save/reopen still require evidence. The native `open_exact_file` method is only a historical foreground fallback. Audio capture rejects silence; click detection and visible enabled-state proof are still mandatory. The 500-file health audit found 83 incomplete MIK records and widespread over-0 dBFS true-peak findings; no embedded Platinum Notes provenance marker was present.

The 2026-09-10 Bala qualification exposed a controller lifecycle defect: a
separate drag reactivated DJ.Studio after hover and could collapse the ephemeral
marker toolbar.  Marker dragging must use one recent hover observation and
`native_drag_preserving_hover`; it must verify unchanged window and foreground
state and must not reactivate between confirmed handle and mouse-down.  A hover,
zoom, screenshot or loaded track is not a grid edit.  Stop after one failed
handle-discovery attempt; record the state mismatch instead of searching by
coordinates.  This patch remains unqualified until the live marker delta,
metronome, save/reopen and unchanged-window gates all pass.

Use one persistent preparation project for the batch. Do not create a project for each song. After the current track has passed saving/persistence checks, remove only its instance from the preparation project and import the next source into that same project. Never delete the source file. Verify the corrected grid remains stored in the DJ.Studio library after project removal; if removing a track would discard its only grid record, report the persistence failure and preserve that record.

Before accepting AI/AI Flex, explicitly review beat-density continuity against the supplied musical BPM reference. Local rates around 1.5x, 2x or 3x can be subdivision errors, not genuine tempo changes. Verify against source pulse and actual metronome; do not automatically halve the whole track when only one section changes density. Use `pulse.py` diagnostics and independent pulse review. Rangabati is a regression case: selected AI Flex changed from ~77 to ~154 after185s while source periodicity still supported ~77. Intro ambiguity remains separate.

Read [trial reliability corrections](references/trial-reliability.md) before import, saving, zoom inspection or metronome checks. Apply F017 when one AI mode creates a localized tempo excursion, and F018 before accepting any apparent half-time metronome result. This supersedes routine full-playback coverage requirements; use independently planned visual and metronome samples.

Apply F019 before rendering: compare the last audible source content with the final regular grid marker and project duration. DJ.Studio may end an Audio export at the last used beat, so an aligned grid can still omit an audible outro. Apply F020 to the actual candidate; high similarity is not enough when the time-warp path collapses missing source frames onto the candidate endpoint.

Read [gain and mastering controls](references/gain-preservation.md) before level work. F021 requires an explicitly unlocked track gain, neutral limiter input and export gain, final encoded-peak measurement, and separate content approval. One numerically successful but incomplete candidate does not establish the shared loudness policy.
