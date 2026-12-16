# Style

One visual language, three registers. This file is the single source of truth for palette and taste; format notes and prompts refer to it rather than repeating colours.

## The look

A smart strategist or architect explained something by hand in a field notebook, and a careful editorial designer tidied the composition without removing the human quality. Clear, warm, credible. Hand-drawn never means cartoon.

- Luminous cream paper (`#FBF7EE`), visible through every wash. Plain white only when asked.
- Charcoal ink (`#2B2B2B`) for lines, text and connectors. Slightly imperfect lines, disciplined hand lettering.
- Pale watercolour washes that group meaning, with soft pigment pooling at the edges. Large stage areas have no hard dark border; small objects (chips, packets, books) may keep a fine ink outline.
- Generous white space. Short labels. One icon per element.
- Keep the whole composition inside the frame, with generous margins. Nothing cropped at any edge.
- No glossy gradients, bevels, hard drop shadows, gold, or corporate-slide polish. A soft tonal change inside one wash, or a faint grounding shadow under a functional object, is fine.

## Palette: watercolour families

Colour is a grouping language. One family per stage, category, owner or idea; reuse it everywhere that group appears (rail, panel, chips, callouts, legend). Never rotate colours for variety. Neutral structure and cross-stage arrows stay charcoal.

| Family | Wash | Edge pigment | Use it for (default) |
|---|---|---|---|
| orange | `#F7E2C2` | `#E5A45B` | start, capture, the visitor or customer |
| blue | `#DCE6F2` | `#7EA6D6` | thinking, judging, AI work |
| green | `#E1E9D8` | `#92AF7F` | checks, code, governance, done |
| yellow | `#F8E9B8` | `#D8B85C` | decisions, combining, attention |
| purple | `#E8E1F0` | `#A894C9` | outcomes, handoff, what the reader gets |
| rose | `#F5DEDB` | `#D99590` | risk, warning, failure path (sparingly) |
| gray | `#ECEAE6` | `#B4AFA6` | optional, inactive, supporting |

Premium means quiet: pale centres, restrained edges, quiet contrast. Never darken or saturate to look richer. Use only the families you need. When two diagrams belong to one story, keep the same family-to-meaning mapping in both.

The older bright whiteboard pastels (`#F4A896`, `#F7E08A`, `#A8D5A2`, `#A8C5DA`, `#C5B8E8`) are retired as defaults. Use them only for the teaching register on a white background when the user asks for a brighter classroom look.

Brand override: when a diagram must match a brand, replace the families with that brand's tints, name each element's colour explicitly, and keep the semantic rule (one meaning, one colour).

## Registers

| Register | When | Treatment |
|---|---|---|
| **Executive hand-drawn** (default for any professional audience) | Leadership, strategy, governance, architecture, team communication | Functional objects, abstract role marks, zero to two prominent figures, quiet watercolour |
| **Teaching sketch** | Learning, onboarding, public explanation | Warmer, a few visual metaphors and expressive figures, brighter pastels allowed |
| **Character-led** | Only when the user asks for characters, or the interaction itself is the subject | Recurring characters carry the story, still with a consistent design |

Raster prompt line for the executive register: "Editorial strategy-sketch register: disciplined ink linework, restrained hand lettering, functional hand-inked objects, sparse restrained figures; no mascots, comic expressions, toy-like robots or children's-book illustration."

Paper and wash line: "Cream cold-pressed watercolour paper; pale translucent watercolour washes with soft pigment at the edges group each stage; charcoal ink lines and text; generous white space."

## Visual vocabulary, in order of preference

1. Functional objects: folder, rulebook, checklist, packet, envelope, browser window, evidence sheet, drawer, dial, timeline, conversation panel.
2. Abstract role marks: small bust, profile, badge, headset, role card, a hand using an object.
3. Restrained characters: only when a person or agent acting is essential to the meaning.

Every object must stand for one named concept in the content contract. If you cannot say in one sentence what an object represents, remove it.

## Actors

- People (visitors, customers, operators) are human figures or busts.
- Deterministic code is a rulebook, checklist, gear or signal, never a robot.
- Transport and handoff are envelopes or parcels; storage is a cylinder, drawer or folder; an interface is a screen or chat panel.
- AI agents: a small role mark or headset badge is usually enough. Use one consistent robot design only when agent embodiment is central, and differentiate roles by the artifact they hold, not by redesigning the robot.
- Once an actor's look is set in a diagram family, it never changes. See `revision-and-canon.md`.

## Language

Business meaning first, mechanism second: the heading says what the stage does for someone ("Remember the journey"); the smaller subheading names what performs it ("Browser JavaScript: tracker + local storage"). Reverse only for an engineering-only audience. Keep internal keys, version suffixes and field names out of visible labels.

## Acceptance test

Reject the image if any answer is yes:
- Would an executive call it cute, cartoonish or mascot-heavy?
- Do characters draw more attention than the idea?
- Did decoration take space from explanation?
- Does any colour mean two things, or does one group appear in two colours?
- Is any object unexplained or redundant?
- Is any official logo drawn by the model rather than composited?
- Is anything cropped at an edge, or does the composition run off the frame?
