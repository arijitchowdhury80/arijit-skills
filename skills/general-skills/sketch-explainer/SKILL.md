---
name: sketch-explainer
description: Makes hand-drawn explainer diagrams (watercolour-and-ink, executive-ready) that show how a system, process, decision or idea works, for business and technical readers. Renders exact-text editable vector sketches with no API key, or illustrated raster images through an image model. Use when asked to explain something visually, draw or sketch how something works, make an explainer, whiteboard or hand-drawn diagram, a visual summary, or a family of matching diagrams. Not for data charts or code-derived architecture diagrams.
---

# Sketch Explainer

Turn an approved set of facts into a clear, hand-drawn visual story: the kind of diagram a strategist sketches in a field notebook, tidied by an editorial designer. Meaning comes first; the drawing serves it.

Out of scope: charts of numbers (use a charting skill), and editable engineering diagrams derived from code, repos or cloud topology (suggest Mermaid, draw.io or an architecture-diagram skill).

## Workflow

### 1. Lock the content contract

Before choosing any visual, write the contract: title, subtitle, and for each stage or element its business heading, technical subheading (if any), items, inputs and outputs, actor type (person, code, AI agent, storage, transport, interface), owner, emphasis (primary, optional, inactive) and colour family. For a simple topic this is a short list; for a system read `references/system-explainers.md` first.

Show the user the breakdown when the facts came from them or are uncertain. Facts must come from the source or the user; the drawing may not invent or rewrite them, and it carries no filler text. Optional branches (a review that happens only sometimes) hang off the stage they belong to; they are not numbered main stages.

### 2. Choose format and register

Read `references/formats.md` and pick the structure from the shape of the idea. The house signature for systems and processes is the **stage matrix**: title, lifecycle rail, then a 2x2 or 3x2 of stage panels.

Read `references/style.md` for the palette and register. The **executive hand-drawn** register is the default for any professional audience: functional objects, sparse figures, quiet watercolour. Colour encodes meaning, one family per group, reused everywhere that group appears.

### 3. Choose how to render

| Path | When | Tool |
|---|---|---|
| **Vector** (default) | Text matters, the diagram is dense, it carries a brand, it must be editable or reproducible, or no image model is available (Claude Code has none) | `scripts/render_sketch.mjs` (`references/vector-renderer.md`) |
| **Raster** | The user wants illustration the kit cannot draw: people, recurring characters, metaphors, painterly scenes | host image tool or `scripts/generate_image.py` (`references/raster-prompting.md`) |
| **Vector, then paint** | Illustrated look with a dependable layout | render vector, get it approved, then pass the PNG as `--ref` to the raster model |
| **Prompt only** | The user asked only for a prompt, or will hand it to an illustrator | write the raster prompt |

### 4. Build it

- Vector: write the scene spec from the contract and run `node <skill-root>/scripts/render_sketch.mjs scene.json --out sketch_explainer_output/<name>`. Leave `height` out so the canvas fits the content. Fix every warning it prints; when it reports shrunken text, cut words.
- Raster: write the prompt as described in `references/raster-prompting.md`: layout in spatial terms, every string in quotes, colour meaning, "no other text, no logos", and a clean space for any logo. Keep within the text budget.
- Make one image unless the user asks for options (then Variant A: clearest; Variant B: more memorable).

### 5. Proofread before showing anything

- Open the PNG and look at it at full size.
- Compare every string with the contract. For vector, use the `rendered_text` list. For raster, cut tiles with `scripts/finish_image.py tiles` and read each one.
- Check connectors, reading order, colour ownership, emphasis (optional still paler than primary) and that no object is unexplained.
- Any mismatch blocks delivery: fix the spec or regenerate.

### 6. Finish

- Logos and ownership marks are composited from the official file, never drawn: `logos` in the vector spec, or `scripts/finish_image.py logo` for raster.
- When the user approves a diagram as canonical, record a baseline and keep later variants on copies (`references/revision-and-canon.md`).
- For a diagram in an existing family, load its canon from `references/canons/` and pass the approved images as references.

## Output

Reply with:
1. **Format and register**: one line on what was chosen and why.
2. **Content breakdown**: the contract, short, so the user can check the facts.
3. **The image**: path to the PNG (plus the SVG and HTML for vector), or the prompt when the user asked for a prompt only.
4. **Proofreading result**: "All N strings match the contract", or what was fixed.

If image generation fails (no key, no package, model unavailable), say what failed, render the vector version instead, and include the raster prompt so the user can use it elsewhere.

## Files

| Path | Read when |
|---|---|
| `references/formats.md` | Choosing the structure; raster prompt skeleton |
| `references/style.md` | Palette, registers, actors, language, acceptance test |
| `references/system-explainers.md` | A system or workflow for business and technical readers |
| `references/vector-renderer.md` | Writing a scene spec |
| `references/raster-prompting.md` | Writing an image-model prompt, edits, logos, proofreading |
| `references/revision-and-canon.md` | Approved baselines, revisions, diagram families |
| `references/canons/` | Project-specific actor and colour canons (load only for that project) |
| `examples/` | Approved reference images and a vector spec |
