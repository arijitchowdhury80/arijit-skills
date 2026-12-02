# Baselines, revisions and diagram families

## When a diagram is approved

1. Save the full-resolution file under a stable, descriptive name (`how-judges-work.png`). Keep the vector spec or raster prompt next to it.
2. Record it: `python3 <skill-root>/scripts/finish_image.py baseline how-judges-work.png --contract contract.md` writes the checksum, size and date. The contract lists exact labels, stage order, colour families, actors, ownership, inputs, outputs and emphasis, plus where the image is published.
3. Make every later variant from a copy. Never overwrite the approved file while experimenting.

## Revising

- Any change to a fact, label, connector, actor, ownership mark or emphasis is a semantic change and needs explicit review, even when the request sounds purely visual.
- Vector path: edit the spec and re-render. Keep the `seed` so unchanged parts stay identical.
- Raster path: follow the edit steps in `raster-prompting.md`. Make one semantic change at a time.
- Proofread at original resolution and compare the whole image against the baseline, not only the edited area. Misspellings, changed numbers, substituted logos and missing connectors block promotion.

## Diagram families (visual canon)

When several diagrams belong to one product, program or story, recurring things are a shared system, not new illustrations each time:

- Write a canon file (see `canons/` for an example): each recurring actor's silhouette, proportions, face language, line weight, mark placement and allowed role variations; recurring artifacts (packets, stores, screens); and the family-to-meaning colour mapping.
- Load the canon and pass the approved prior image as a reference (`--ref`) before generating the next one. A text description alone does not hold a character's identity across runs.
- Role differences are an additive layer: expression, posture, label, the artifact held. Never redesign the base actor because its job changed.
- Reject a new image if a recurring actor or artifact would not be recognised as the same one side by side.

## Progressive state

When a shared store fills up across stages, draw it as a shared rail or shelf spanning the stages, colour each record by the stage that creates it, and show the order of creation. Do not draw the full store in stage one. Mark data that is optional, operational, reserved or unused as such.
