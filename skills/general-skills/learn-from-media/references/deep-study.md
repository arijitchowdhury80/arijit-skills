# Deep study

Use this workflow when the user asks for exhaustive learning, tools and references, chart methodology, motion patterns, a multi-hour source, or a collection that will be reused. Sensitivity to missing words, visual steps, and exceptions stays the same at every duration. The 10-minute window controls working memory and restart cost.

## Capture and resume

1. Prepare a study with `study prepare --youtube URL --out DIR` or `study prepare --media FILE --out DIR`. Optional: `--transcript FILE`, `--language CODE`, or `--from-job PRIOR_CAPTURE_DIR`. Use `--duration TIME` for transcript-only work without a trusted source duration. Attach a verified excerpt with `study attach --study DIR --media FILE --offset SOURCE_START`. Confirm that a supplied transcript or excerpt belongs to the same source and timeline before interpreting it.
2. Run `study collect --study DIR --windows 1-3`. You can add `--fetch-video` for permitted YouTube acquisition. It fetches only selected bounded windows and saves each completed media window and evidence pass. Add `--high-resolution` for fine chart or UI labels that need a sharper source. The same command skips completed passes and retries failures. `--track speech|vision|both` selects the work. Audio without captions uses word-aligned Whisper timing and six seconds of overlap at each window edge. A cue that crosses a boundary can appear in both windows and is marked as context outside its midpoint window. Listen across boundaries when a sentence or technical name is clipped. Add `--verify-speech` when audio is available to run a separate Whisper check against the captions. Compare `speech-check.json` with the preserved original. Review disagreements rather than overwriting source text. A short sample and a multi-hour course use the same model and review rule.
3. Read `coverage.json` and each `window.json`. Compare caption order and end time to source duration and inspect suspicious gaps. Mark a caption range as unavailable if it falls outside the observed track. Full-window visual evidence means video was available across the window and sampled. It does not mean someone watched it continuously.
4. Open the actual frames. The collector samples regularly and adds frames around scene changes. Apple Vision records candidate text, bounding boxes and confidence when available. Read critical numbers, symbols, software labels, and settings against the frames. Use `study focus --study DIR --window N --start TIME --end TIME --fps 4` for motion, fast overlays, or moments where regular samples are insufficient. Choose a higher rate when timing matters. Review actual motion with a source excerpt when stills are ambiguous. Focus ranges are limited to 60 seconds and must stay inside a window.

## Review each window

Read the speech records and use the adjacent window for context when a thought crosses the boundary. Review the actual visual evidence. For each segment, explicitly look for these categories or record why they are absent or uncertain:

- Lessons, concepts, steps, methods, and examples.
- Named tools, libraries, versions, resources, links, and assets. Keep the spoken label separately from a spelling correction or a verified match. Treat extracted description URLs as leads.
- Screen-only actions, chart labels, motion patterns, captions, and settings. Separate what the recording shows from what the speaker claims.
- Conditions, exceptions, conflicting statements, unsupported claims, and open questions.

Save each reviewed window with `study review --study DIR --window N --input REVIEW.json`:

```json
{
  "speech_reviewed": true,
  "visual_reviewed": true,
  "gaps": [],
  "items": [
    {
      "kind": "method",
      "name": "Short source-derived name",
      "detail": "What the instructor does, and the condition that matters.",
      "start": 12.4,
      "end": 18.0,
      "evidence": ["R000001", "0001-F0003"],
      "confidence": "observed"
    }
  ]
}
```

`kind` accepts lesson, tool, library, asset, method, step, example, rule, exception, claim, animation, visual-pattern, and reference. Confidence is named, observed, verified, inferred, or uncertain. Check IDs against this window's records and frames. Cite transcript and screen evidence where both matter. Set a review boolean to false for an unreviewed track and explain the missing coverage. Treat unresolved ranges as partial even if the available portion was reviewed.

For trading lessons, record the instructor's market and timeframe, setup context, entry, invalidation, exit, exceptions and examples where observed. Tie chart claims to actual frames. Preserve the difference between a demonstrated rule, an anecdote, and evidence of performance. A lesson summary makes no independent performance claim.

Use `study inventory --study DIR` to read committed findings from completed windows. Only then merge duplicate references and map the methods, preserving exceptions and timestamps. Report independently the number of speech windows, sampled visual windows, reviewed windows, and open gaps. Report full-source review only when the evidence supports it.


## Draft and export from the normal study entry point

- `study collect` records failures per window, continues other windows, and returns a nonzero exit code when collection errors remain. Rerun the same command to recover unfinished windows. Use `--fail-fast` to preserve first-error behavior. A missing frame in a previously completed checkpoint is reported separately and rebuilt from the source on collection. A repair affecting existing review evidence archives the prior review.
- `study collect --track vision --visual-interval 0.5` uses the same half-second visual baseline throughout the selected range, in addition to scene cuts. The ordinary five-second baseline remains the default. Use denser evidence for fast visual changes and confirm both capture and interpretation before quoting exact UI settings.
- `study draft --study DIR` produces checkpointed local machine drafts with cue/frame IDs. It uses `qwen3-vl:8b-instruct` through an Ollama listener at `127.0.0.1:11574`. An output-limit response is discarded and retried once with a shorter response format. Completed batches can be reused on rerun. Machine drafts carry an unreviewed status and never become review records automatically.
- `study draft --study DIR --bounded` is a separate drafting mode for comparison. It requests up to nine structured findings per two-minute batch and includes more OCR text from focused captures. Inspect `bounded-draft.json` and its `failed_batches` list. Successful batches survive failures and are reused on rerun. Quoted labels in visual-pattern and animation findings are held for review when the cited frames’ OCR cannot confirm them. Bounded drafts remain unreviewed.
- `study draft --study DIR --grounded` writes a JSON and Markdown evidence draft from captured tracks. It keeps primary captions and speech cross-checks separate and only reports chart intervals from explicit headers. Visible order and marker text carry playback evidence without inferring execution time, fills or account mode. OCR and captions can misread the source. Connections between spoken rules and chart observations remain held for review. Use `--windows N --focus-range START END` to reproduce the benchmark's two frames and six seconds of adjacent caption context. Add `--caption-lookback SECONDS` for an earlier rule while saving a separate result. The draft can match an explicitly labeled Eastern premarket time range to the same spoken endpoints and the high, low and screenshot instruction. An alignment does not establish exact candles, prices or later actions.
- `study detail --study DIR --window N --at TIME --region X Y WIDTH HEIGHT` captures a small region from the source frame at its original resolution, saves enlarged crops, and records alternative OCR readings with the source hash and requested playback time. Review the crop before using its value, especially when readings disagree. The region uses source pixels measured from the upper-left corner.
- `study review --study DIR --window N --input REVIEW.json` is the approval step, after the reviewer actually inspects the referenced materials. Review flags and disclosed gaps stay with the result.
- `study export --study DIR` emits `guide.md` and `export.json` from recorded reviews, preserving relative frame/caption links and timed links to YouTube or the original local recording. It requires a review record for every window unless `--allow-partial` is explicit. A complete review record can still flag unresolved evidence.
