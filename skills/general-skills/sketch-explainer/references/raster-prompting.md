# Raster prompting (image models)

Use the raster path when the picture needs illustration that the vector kit cannot draw: painterly objects, people, recurring characters, metaphors, scenes. The trade is that an image model may misspell, drop or move things, so every raster image is proofread.

## Which tool

1. The host's own image tool, when it has one (Codex and ChatGPT have one; Claude Code does not).
2. `scripts/generate_image.py` with `GEMINI_API_KEY` or `OPENAI_API_KEY` in the environment:

```bash
python3 <skill-root>/scripts/generate_image.py --prompt-file prompt.txt --aspect 3:2 --size 2K \
  [--ref approved-diagram.png --ref actor-sheet.png] [--provider gemini|openai] [--n 2] --out out/diagram.png
```

It tries the current model ids in order (override with `SKETCH_GEMINI_MODELS` / `SKETCH_OPENAI_MODELS`), writes a `.json` sidecar with the prompt, model and checksum, and supports reference images for consistency and edits. As of December 2026 both Google's Nano Banana models and OpenAI's gpt-image models render diagram text well; both still slip on long or numerous labels, so the text budget below applies to both. Model ids move quickly: if the whole chain fails with "not found", check the provider's model list and set the env var.

## How to write the prompt

Current image models follow long, structured prompts well. Write as much as the layout needs; a dense stage matrix needs 400 to 800 words. Order:

1. What it is and the exact title in quotes.
2. Register and material lines from `style.md`.
3. The layout in plain spatial language: "a lifecycle rail of six chevrons across the top; below it two rows of three panels".
4. Each element in reading order with exact quoted text, family colour, anchor object and position.
5. Connectors and what they mean.
6. The colour meaning, stated once.
7. Constraints: "Render every quoted string exactly as written. No other text. No logos, wordmarks or watermarks. Leave a clean empty area in the top-right corner."

Quote every string you want drawn; unquoted words get paraphrased or drawn as pictures.

## Text budget

- Labels of one to six words. Items of about eight words at most.
- Aim for under about 150 rendered words per image. Past that, move detail to a companion note or switch to the vector path.
- Numbers, version strings and proper nouns are the most error-prone: keep only those that matter.

## Variants

Make one image unless the user asks for options. When they do: Variant A is the clearest teaching version; Variant B is more memorable or metaphorical. Use `--n` for several draws of the same prompt and pick the most accurate, not the prettiest.

## Edits

Image models are unreliable at narrow edits: changing one face can move text elsewhere. For any edit:
1. Copy the approved baseline; never edit it in place.
2. Pass it with `--ref` and state the change and the invariants: "Change only the robot's expression in panel 3. Do not change any text, position, colour or connector."
3. Compare the whole result with the baseline, not only the edited area.
4. Prefer deterministic fixes where possible: composite a logo, or re-render the vector version.

## Logos

Never ask the model to draw, approximate or stylise a logo. Ask for a clean empty area, then:

```bash
python3 <skill-root>/scripts/finish_image.py logo out/diagram.png --logo path/to/official-mark.png --corner top-right --height 64
```

Use `--at x,y` for ownership marks placed beside a component.

## Proofreading (required for every raster image)

```bash
python3 <skill-root>/scripts/finish_image.py tiles out/diagram.png --grid 3x2 --out-dir out/proof
```

Read every tile. Write down each visible string and compare it with the content contract: spelling, numbers, missing or extra text, connectors, colour ownership, emphasis, logos. Any mismatch blocks delivery: regenerate (with the image as `--ref` and the correction stated), or fall back to the vector path.
