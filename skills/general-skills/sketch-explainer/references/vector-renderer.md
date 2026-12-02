# Vector renderer (exact text, editable, no API key)

`scripts/render_sketch.mjs` turns a scene spec (JSON) into a hand-drawn PNG, an editable SVG and a self-contained HTML file. Every string is typeset from the spec, so nothing is misspelled; the same spec always gives the same picture, which keeps approved baselines stable. It uses rough.js linework, a hand-lettering font (Kalam), watercolour washes made with SVG filters, and about 150 Lucide icons redrawn in ink. All assets are bundled; it works offline.

```bash
node <skill-root>/scripts/render_sketch.mjs scene.json --out sketch_explainer_output/my-diagram   # --scale 2 is the default
node <skill-root>/scripts/render_sketch.mjs --list-icons
```

Needs Node 18+ and Playwright with Chromium (`npm i playwright && npx playwright install chromium`; the detect-search skill's install is reused when present). Set `SKETCH_CHROMIUM` to use a specific browser binary.

The script prints JSON: file paths, the PNG's sha256, `rendered_text` (every string it drew, for the proofreading pass), the icons used, `notes` (text it shrank to fit) and `warnings` (overflow, unknown icon, dropped item). It exits with code 3 when there are warnings. Fix every warning before showing the image.

## Spec

```json
{
  "title": "How Three Judgments Become One Accountable Score",
  "subtitle": "Semantic judgment by agents. Mechanical governance by code.",
  "width": 1800,
  "layout": { "type": "stage-matrix", "cols": 3 },
  "stages": [
    {
      "family": "orange",
      "rail": "Freeze",
      "heading": "Freeze one fair starting point",
      "sub": "Frozen evaluation packet",
      "icon": "folder-lock",
      "input": "Input from stage 2: visitor context",
      "items": [ { "icon": "circle-help", "text": "Visitor question" }, "Answer + evidence hashes" ],
      "note": "One answer, frozen before judging, identical for all judges.",
      "emphasis": "primary"
    }
  ],
  "legend": { "blue": "AI judges", "green": "Deterministic code" },
  "footer": ["Agent Studio in a new light", "Three independent judges, one shared body of evidence."],
  "logos": [ { "file": "brand/mark.png", "corner": "top-right", "height": 56 } ],
  "paper": "cream",
  "seed": "judges-v1"
}
```

Top-level fields:

| Field | Meaning |
|---|---|
| `title`, `subtitle` | Exact header text |
| `width` | Canvas width in px (default 1600). Omit `height`: the canvas then fits the content. Set it only to force a size |
| `layout.type` | `stage-matrix`, `steps`, `stack`, `grid`, `wheel`, `free` |
| `stages` / `layers` / `cards` / `spokes` | The content units for the layout (aliases; `stages` works everywhere) |
| `legend` | `{family: label}`; add when a colour means something beyond its own panel |
| `footer` | One string or `[headline, line]` |
| `logos` | Exact image files composited as-is (path relative to the spec). `corner` or `x`/`y`, `height`, `aspect` (width/height) |
| `paper` | `cream` (default), `warm`, `white`, or a hex |
| `families` | Override or add colour families: `{"brand": {"wash": "#..", "edge": "#..", "ink": "#.."}}` |
| `seed` | Changes the hand-drawn wobble; keep it fixed for a baseline |

Unit fields: `family`, `heading`, `sub`, `icon`, `items` (strings, or `{icon, text, bold, muted}`), `note`, `input` (shared-input tag at the top of the panel), `aside` (a dashed, visibly secondary callout at the panel's foot for an optional branch, such as "Optional: a person reviews refunds over $500"; string or `{text, icon, family}`), `rail` and `railSub` (stage-matrix chevrons), `emphasis` (`optional` or `inactive` renders paler). Wheel spokes use `heading` + `sub` (or `items`, joined).

Common icon words (phone, robot, warning, money, checklist, warehouse and so on) are mapped to the nearest bundled icon and reported in `notes`.

Layout options:
- `stage-matrix`: `cols` (default 2 for up to four stages, else 3), `rail: false`, `connectors: false`.
- `steps`: `direction: "vertical"`, `rail: true`.
- `stack`: `bracket: ["You see this", "You never see this"]`.
- `grid`: `cols`.
- `wheel`: `hub: {heading, icon, family}`.
- `free`: `elements`, each with `type` and absolute coordinates:
  `box {x,y,w,h,family,text}`, `diamond {x,y,w,h,family,text}`, `circle {x,y,d,family,text}` (x,y = centre),
  `text {text,x,y,size,weight,width,anchor}`, `arrow {points:[[x,y],...],label,curve,family}`,
  `icon {name,x,y,size,family}`, `number {n,x,y,d,family}`, `wash {x,y,w,h,family}`.

## Writing a good spec

- Fill the content contract first; the spec is a direct copy of it.
- Headings: six words or fewer. Items: about eight words. If the renderer reports shrinking, cut words rather than accept small type.
- No filler. If you have nothing true to say in a field, leave it out ("Pipeline table, stage 2 of 6" is filler). When the user gives only names, show the names, say in the reply that the stages have no descriptions yet, and ask for them; do not invent business meaning.
- An optional step that branches off a stage is an `aside` on that stage, not a numbered stage of its own; numbered stages are the main path.
- Two to four items per panel. More than five means the stage should split or the detail belongs in a companion note.
- Pick icons from `--list-icons`. Prefer the object the reader already associates with the idea (folder for a packet, scale for judgement, gauge for scoring).
- After rendering, open the PNG and look at it. Check `rendered_text` against the contract line by line.

## Vector, then paint

For an illustrated look with a dependable layout: render the vector version first, get the content approved, then pass the PNG to `generate_image.py --ref` with a prompt that says to repaint it in the illustrated register while keeping every word, number, position and connector unchanged. Proofread the painted result against the vector version; the vector version remains the source of truth.
