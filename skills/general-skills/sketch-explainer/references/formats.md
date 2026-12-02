# Formats

Pick the structure from the shape of the idea, not from the subject. Ask one question: what does the reader need to see first?

| Reader needs to see | Format | Vector layout |
|---|---|---|
| A journey of 3 to 6 stages, each with real detail, for a mixed audience | **Stage matrix** (house signature) | `stage-matrix` |
| A short ordered sequence with light detail | **Linear steps** | `steps` |
| A decision with branches ("what happens if") | **Flowchart** | `free` |
| What sits on top of what, visible vs hidden | **Layered stack** | `stack` |
| Equal parts around one centre | **Wheel** | `wheel` |
| Parallel items compared on the same attributes, or a 2x2 | **Grid / matrix** | `grid` |
| A loose landscape of related ideas | **Concept map** | raster, or `free` |

Tiebreakers:
- Stack or steps: are the layers present at the same time (stack) or done one after another (steps)?
- Wheel or concept map: are the outer parts flat and equal (wheel) or do they branch and relate to each other (concept map)?
- Grid or concept map: is there a clear comparison axis (grid)?
- Steps or stage matrix: if a stage needs more than two short lines to be understood, use the stage matrix.
- For human, emotional, coaching or advisory topics, prefer steps, wheel or concept map, and keep words like pipeline, output, branch and architecture out unless they genuinely fit. Do not force two outcomes onto what is really one journey.
- If the reader needs an editable engineering diagram derived from code or cloud topology, this skill is the wrong tool. Say so and suggest Mermaid, draw.io or an architecture-diagram skill.

## Stage matrix (house signature)

This is the format of both approved examples in `examples/`. Use it for systems, operating models, AI workflows and processes that business and technical readers must both understand.

Anatomy, top to bottom:
1. Literal title, one-line subtitle that says what the reader experiences and what the system does underneath.
2. Lifecycle rail: one chevron per stage, number plus one verb ("Freeze", "Review", "Score").
3. Stage panels in a 2x2 (four stages) or 3x2 (five or six). Never six narrow columns.
   Each panel: number badge, business heading, smaller technical subheading, one anchor object, two to four short items, optional one-line note.
4. Optional closing value statement, only if it adds meaning.

Reading order is carried by the number, the rail position, the panel position and the connector, all four consistent. Shared inputs are labelled at every stage that consumes them. Optional or inactive stages are visibly paler (`"emphasis": "optional"`).

## Linear steps

Three to five steps left to right (vector `steps`), or five to eight top to bottom (`"direction": "vertical"`). Each step: number, short label, one icon, one or two short items. Arrows between steps. Add the rail only when the step names alone tell the story.

## Flowchart

Start and end as rounded boxes, decisions as diamonds, actions as boxes. The flow runs top to bottom; a decision branches left and right with "Yes" and "No" on the arrows. Labels of two to six words inside shapes. Use `free` with explicit coordinates: lay out on a 20 px grid, keep 60 px or more between shapes, and route arrows with right angles. Avoid flowcharts for topics without real decision points.

## Layered stack

Three to six horizontal bands, most visible at the top and most hidden at the bottom. Each band: bold name on the left, a short italic caption under it, and two to four white chips (icon plus label). Add the "You see this / You never see this" bracket only when there is a real visible-hidden split.

## Wheel

One hub (one to three words) with four to eight equal spokes. Each spoke: icon, bold label, one-line caption. Spokes have no order; if they do, use steps. For a flywheel or loop where each part feeds the next, use `free` with curved arrows between the spokes instead.

## Grid / matrix

Card grid: parallel items with the same structure, each card with icon, bold name, two to four bullets. Colour groups cards by category, not by position, and gets a legend when it carries meaning.

2x2: two labelled axes when the position measures two dimensions; reading-order arrows when the quadrants are stages (then it is a stage matrix). One colour family per quadrant.

## Concept map

Central node, three to six primary branches with relationship words on the lines ("includes", "depends on"), two or three sub-nodes per branch. Organic, not symmetrical; avoid crossing lines. This shape is better drawn by an image model (raster path) or with `free`; it has no automatic vector layout.

## Raster prompt skeleton (any format)

```
[Format] explainer titled "[exact title]" in large hand-lettered ink at the top; subtitle "[exact subtitle]".
[Register line from style.md.] [Paper and wash line from style.md.]
Layout: [grid, rail, bands, hub; give positions: "top-left panel", "second row, right"].
[For each element, in reading order:] Panel 1, [family] wash: number "1", heading "[exact]", subheading "[exact]",
  anchor object [concrete object], items "[exact]", "[exact]".
Connectors: charcoal arrow from panel 1 to panel 2 labelled "[exact]".
Colour meaning: [family] = [meaning]; reuse it wherever that group appears.
Text: render every quoted string exactly as written; no other text, no logos, no watermarks.
Leave a clean empty area [where] for a logo to be added later.
```
