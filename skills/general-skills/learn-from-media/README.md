# Learn from Media

Use this skill to turn a recording into timestamped evidence and a guide someone can inspect. It accepts video files, YouTube links, transcripts, and Instagram references. The study workflow checkpoints long recordings by window, separates speech from visual evidence, and records review before exporting a checked guide.

![Workflow from media intake to reviewed Markdown](workflow.png)

## Run the skill

From this directory, use Python 3.12 and install FFmpeg and ffprobe. Node is used for YouTube acquisition. Apple Vision OCR requires macOS with Swift available. Capture and grounded drafting can run without a local language model. New Whisper installations can fetch their transcription model when needed.

    uv venv --python 3.12
    uv pip sync requirements.txt
    .venv/bin/python scripts/media.py doctor
    .venv/bin/python scripts/media.py study prepare --media recording.mp4 --out study
    .venv/bin/python scripts/media.py study collect --study study
    .venv/bin/python scripts/media.py study draft --study study --grounded

See the [skill instructions](SKILL.md), [deep study](references/deep-study.md), and [review input format](references/deep-study.md#review-each-window). For local generative drafts, start Ollama on 127.0.0.1:11574 and make qwen3-vl:8b-instruct available there. Source capture and grounded drafting do not require Ollama.

## Give the output to another agent

Give the next agent the study folder or a copy that preserves relative paths. The folder contains JSON timestamps, evidence IDs, and stage status. Grounded drafts include Markdown and JSON for candidate evidence. Reviewed windows include review.json with checked findings and listed gaps. The exported guide.md is a readable, linked entry point. The Instagram library uses its own catalog JSON.

The output supports retrieval and review. A downstream build still needs a project brief, account and content inputs, current platform checks, and acceptance tests. Review statuses and evidence gaps travel with the study.

## Verify

    .venv/bin/python -B -m unittest discover -s scripts -q

[Editable workflow SVG](workflow.svg)
