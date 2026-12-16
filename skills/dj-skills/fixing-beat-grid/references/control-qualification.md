# Live controller qualification

Do not begin a music grid stage unless the controller accepts a runtime certificate for the exact release. The certificate proves the current Mac and DJ.Studio build can perform the required actions; component tests and historical evidence are insufficient.

Required proof:

- one exact selected source becomes one loaded track;
- a native whole-grid drag produces a uniform nonzero shift across all markers;
- a native isolated-marker drag moves exactly one marker and preserves order;
- captured DJ.Studio app audio is non-silent, the metronome is visibly enabled, and at least four clicks are detected;
- a saved ordered marker hash is identical after returning Home and reopening the same project;
- the same preparation project is reused; and
- DJ.Studio's external-display window bounds do not change.

For owner-concurrent import, use [background import control](background-import.md). The old native Go-To file-sheet method repeatedly stalled and is not qualified for this background requirement. Verify exact source identity and track count before any grid action; the import-only evidence does not qualify the rest of this gate.

Use short metronome captures at independently selected checkpoints. A WAV container, playback movement, or a visible metronome button alone is not evidence. Silence blocks the run.

After qualification, target a complete grid attempt within six minutes and inspect no more than two automatic candidates before recording a diagnosis. This target prevents open-ended experiments; it does not lower musical acceptance or abandon the source.
