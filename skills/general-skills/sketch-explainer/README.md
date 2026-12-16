# Sketch Explainer

Hand-drawn, executive-ready explainer diagrams that make a system, process or idea understandable to business and technical readers at once.

It turns an approved set of facts into a visual story, picks the right structure, and renders it in one of two ways:

- **Vector (default):** an exact-text, editable sketch (PNG + SVG + HTML) from a short JSON spec. No API key, no misspellings, same spec gives the same picture.
- **Raster:** an illustrated image from Gemini or OpenAI image models, for people, characters and metaphors, with a required proofreading pass.

| Vector render (exact text, from `examples/specs/how-judges-work.vector.json`) | Approved raster (illustrated) |
|---|---|
| [![Vector render](examples/how-judges-work-vector.jpg)](examples/how-judges-work-vector.jpg) | [![Raster](examples/how-judges-work.png)](examples/how-judges-work.png) |

## Core rules

1. **Meaning before styling.** Lock the content contract (stages, labels, actors, ownership, inputs, outputs, emphasis) before drawing.
2. **Business meaning first.** Plain-language heading, then a smaller technical subheading.
3. **Colour carries meaning.** One watercolour family per group, reused everywhere that group appears.
4. **Hand-drawn is not cartoon.** Functional objects, sparse figures, quiet washes, generous white space.
5. **Logos are exact.** Composited from the official file, never drawn by a model.
6. **Families stay consistent.** Recurring actors and colours follow a canon; approved baselines are never overwritten.
7. **Proofread everything.** Every visible string is checked against the contract before delivery.

## Structures

Stage matrix (the house signature: title, lifecycle rail, 2x2 or 3x2 stage panels), linear steps, flowchart, layered stack, wheel, grid or 2x2, concept map. See `references/formats.md`.

## Quick start

```bash
# Vector: needs Node 18+ and Playwright with Chromium
node scripts/render_sketch.mjs examples/specs/how-judges-work.vector.json --out sketch_explainer_output/judges
node scripts/render_sketch.mjs --list-icons

# Raster: needs GEMINI_API_KEY or OPENAI_API_KEY in the environment
pip install -U google-genai openai pillow
python3 scripts/generate_image.py --prompt-file prompt.txt --aspect 3:2 --size 2K --out sketch_explainer_output/diagram.png

# Finishing
python3 scripts/finish_image.py logo diagram.png --logo official-mark.png --corner top-right --height 64
python3 scripts/finish_image.py tiles diagram.png --grid 3x2 --out-dir proof/
python3 scripts/finish_image.py baseline diagram.png --contract contract.md
```

Never put API keys in the skill folder.

## File map

| Path | Purpose |
|---|---|
| `SKILL.md` | Runtime workflow |
| `references/formats.md` | Choosing a structure; raster prompt skeleton |
| `references/style.md` | Palette, registers, actors, language, acceptance test |
| `references/system-explainers.md` | Content contract for business + technical system diagrams |
| `references/vector-renderer.md` | Scene spec reference |
| `references/raster-prompting.md` | Image-model prompts, text budget, edits, logos, proofreading |
| `references/revision-and-canon.md` | Baselines, revisions, diagram families |
| `references/canons/` | Project-specific canons (Algolia Agent Studio) |
| `scripts/render_sketch.mjs` + `scripts/sketch_kit/` | Vector renderer (rough.js MIT, Kalam OFL, Lucide ISC; licences in `sketch_kit/licenses/`) |
| `scripts/generate_image.py` | Raster generation and edits (Gemini or OpenAI) |
| `scripts/finish_image.py` | Logo compositing, proofreading tiles, baseline records |
| `evals/` | Behaviour evals and trigger set |
| `examples/` | Approved images and a vector spec |

## Changelog

- **v3 (2026-12):** vector renderer with exact text; one palette and style file (old bright pastels retired as defaults); stage matrix as a first-class format; raster script rebuilt for current Gemini and OpenAI image models with reference images, aspect and size; logo compositing, proofreading tiles and baseline records as scripts; Agent Studio specifics moved to a canon file; evals added.
- **v2 (2026-08):** executive hand-drawn register, watercolour families, business + technical contract.
- **v1 (2026-06):** six whiteboard formats and Gemini image script.
