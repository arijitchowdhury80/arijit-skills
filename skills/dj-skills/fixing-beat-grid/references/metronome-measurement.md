# Actual DJ.Studio metronome measurement

## Capture

The demonstrated macOS method used `catap` 0.6.0 (CoreAudio process taps). DJ.Studio audio came from bundle `dj.studio.app.helper`, not the main UI process. Inspect current process availability rather than hardcoding transient process IDs. Use the existing authorized audio-capture setup; no microphone, routing driver, or global output-device change was needed.

In an isolated Python environment with catap, NumPy, and SciPy:

```sh
catap record --bundle-id dj.studio.app.helper -d 60 -o /absolute/checkpoint-capture.wav
```

Control playback and the metronome in DJ.Studio using the available UI tool. Verify playback advances and that the metronome is enabled. Record enough time at each chosen position for an actual comparison; seek changes and capture startup introduce delays. Capture completion finalizes the WAV. A recording starting successfully is not evidence that the desired checkpoints were captured.

Create calibration with actual DJ.Studio clicks: temporarily mute the music channel, record accented and ordinary metronome sounds, and restore the music channel. Record the sample rate and output-level configuration. Recalibrate after changes that invalidate the click template. Turn the metronome off for clean controls/export preparation; never add synthetic clicks to the final audio.

## Measure actual clicks

`scripts/measure_clicks.py --calibration PATH --capture PATH --output PATH` extracts click times with the demonstrated template method. Dependencies: NumPy and SciPy. It is a timing extractor, not a beatgrid approval tool. It does not edit audio or the DJ database.

Its default calibration assumptions match the original 48 kHz capture: at least two isolated clicks, normalized peaks above 0.1, and template matching amplitude above 0.7. Confirm the detected clicks correspond to the captured metronome and that none are missing. Thresholds and template geometry are not guaranteed across output levels/rates or every sound configuration.

## Compare with independent music

1. Decode the backed-up source to mono for analysis. The original implementation used FFmpeg and 2 kHz downsampling for waveform correlation; keep full-quality files unchanged.
2. Find each captured musical segment in the original using waveform correlation. Normalize correlation by both segment energies. For steady unchanged-tempo music, the demonstrations used five/eight-second segments. Strong matches were roughly 0.85–1.0. Repetitive loops can produce multiple strong offsets; inspect competing matches and continuity. For stretched/variable music, a single rigid time offset may not describe a segment; reject that assumption rather than report misleading errors.
3. Obtain beat estimates independently from the click-free original. The demonstrations used official CPJKU Beat This `final0` and `final1` models, 22050 Hz mono input, `Audio2Beats(..., dbn=False)`, PyTorch inference, and MPS where available. Models and runtime may change; use official documentation and retain model/version identifiers.
4. Transform actual click timestamps through the verified source/capture time mapping. Compare with independent beats, retaining signed error, absolute error, distributions, and individual exceptions—not only a median.
5. A beat detector run on metronome-containing audio can simply follow the metronome. Subtracting click templates may leave leakage. Prefer independent original-audio references or a separately captured metronome-off control. For Kalo, separate on/off playback was waveform-aligned before comparing clicks to beats detected solely in the clean capture.
6. Validate clean exported audio independently. For a steady track, fit a fixed-BPM phase and examine residuals throughout the song. Explicitly resolve half/double-time ambiguity; circular means can fail when opposing beat phases cancel. Do not treat sparse/offbeat predictions as an accurate count of every musical beat.

## Failed methods to avoid

- Nearest spectral-transient proximity as ground truth: a deliberately shifted 150 ms control also scored well in dense percussion.
- Assuming a 75 BPM preview must have exactly 0.8-second click spacing while its grid follows groove.
- Calling source-grid agreement proof that the exported MP3 has been stabilized correctly.
- Claiming subjective listening merely because a WAV was captured or metronome playback was enabled.

References: https://github.com/CPJKU/beat_this and https://github.com/sbetko/catap. These analysis tools supplement DJ.Studio; they do not perform the requested grid edits or audio rendering.

## Native-corrected Shadher follow-up

Actual corrected-grid capture contained 127 detected clicks across early/middle and late recordings. Nine complete five-second windows matched the separate clean DJ.Studio playback using a 300–3000 Hz amplitude envelope, low-pass 40 Hz and 500 Hz sample rate; normalized envelope correlations were approximately 0.93–0.984. A seek-spanning window was rejected. Beat estimates were computed only on the click-free control, never on the metronome recording.

Raw waveform correlation failed because processed waveforms differed between playbacks; it was not silently relaxed. Envelope matching supplies a timing correspondence with different limitations. Verify continuity and rhythmic ambiguity; do not equate its confidence values with raw-waveform matches. Observed timing estimates mostly agreed within about 30 ms, with isolated model disagreements reaching about 58 ms and 40 ms. Preserve these exceptions; sampled agreement does not establish all beats/downbeats or the ending. End-to-end MP3 validation remains pending.

## Local exceptions after a global correction

Preserve the global-corrected snapshot before local edits. A successful full pass can reveal isolated residuals even when the average offset is small. Resolve those positions independently, move only intended markers, verify all other marker times remain unchanged, then re-record the affected passage with DJ.Studio's actual metronome. Retain both pre- and post-correction evidence. Reuse unaffected coverage only when its marker timings and playback tempo are unchanged.

Fixed-tempo clean-render fitting is appropriate only for a deliberately fixed-tempo output. Do not apply one linear fit to a variable-tempo diagnostic recording or a percussion stem with long pulse-free gaps. Missing beat predictions in such gaps are not a measured grid error.

For stabilized or locally warped playback, use the separately rendered clean audio as the matching reference when source-to-playback rigid window matching is invalid. Independent beat models must be run only on that click-free reference. Record the reference provenance and preserve original-source alignment checks separately. A model-fitted global phase can disagree with direct actual-click timing; audit the exact exception with strongly matched clean audio rather than automatically moving another marker. Preserve measured residuals and uncertainty in completion language.

Reusable scripts: `scripts/validate_fixed_render.py FILE EXPECTED_BPM OUTPUT_JSON --rhythm-start SECONDS --rhythm-end SECONDS`; `scripts/check_render_content.py ORIGINAL RENDER OUTPUT_JSON [EXPECTED_TIME_RATIO EXPECTED_OFFSET]`. The optional content mapping restricts matches to ±1s around an independently established monotonic mapping, preventing repeated-chorus false positives. These are diagnostics, not automatic approval or subjective listening.

The self-contained `scripts/validate_metronome.py CLEAN_AUDIO OUTPUT_JSON CAPTURE... --refs-json BEAT_REPORT --calibration CLICK_CALIBRATION` uses `metronome_capture.py` for actual-click extraction and clean-reference envelope matching. It was rerun against delivered Menoka:64 rhythmic windows matched, maximum29.15ms. Capture silence/fades remain explicitly outside beat-model approval.

## Accent-safe click counting

DJ.Studio accents some metronome clicks. After template correlation and spacing constraints identify a periodic click train, retain both accented and ordinary clicks. A second amplitude-percentile filter can delete ordinary clicks and create a false half-time BPM. Record the raw click count, intervals and detected BPM; if the result conflicts with the visible BPM by a simple ratio, inspect missed alternating clicks before judging the grid.
