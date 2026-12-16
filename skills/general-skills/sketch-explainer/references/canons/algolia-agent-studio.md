# Canon: Algolia Agent Studio diagrams

Load this only for diagrams about Algolia Agent Studio, the concierge engagement flow, or the judge framework. Approved references: `examples/how-personalized-concierge-engagement-works.png`, `examples/how-judges-work.png`.

## Agent design

- One canonical Agent Studio agent for every role (Greetings Agent, Orchestrator, Skeptic, Referee, Advocate). Roles differ only by expression, posture, label and the artifact held: conversation bubbles and choices for the Greetings Agent; a context bundle (journey, greeting, choices, response) for the Orchestrator; a tablet and lens for the judges.
- Base: white rounded head with a dark faceplate and two soft glowing eyes, over-ear headphones, light body. Approachable and clearly mechanical, never childish or science-fiction.
- Every depicted agent carries the exact official Algolia symbol on the chest, same position and scale family. Composite it from the repository-owned file (for example `algolia-search-audit/Algolia-mark-blue.png`); never let the image model draw it.
- aRRIe, when named, is this agent with a small cap, over-ear headphones and a bow tie: a warm professional concierge.

## Other actors

- Visitors and operators: restrained human figures, editorial proportions.
- JavaScript controllers and handoff code: rulebooks, checklists, envelopes. Label handoff code explicitly ("This is code, not an agent").
- Browser memory: two storage cylinders, localStorage (optional, paler) and sessionStorage (primary, stronger).

## Ownership marks

A small Algolia mark sits beside components owned by Algolia (Agent Studio agents, the chat widget). Never beside generic JavaScript, browser APIs or third-party components. One larger artifact-level mark in the top-right corner.

## Colour mapping used in the approved pair

orange = browsing and capture; green = understanding and deciding (concierge) or code verification (judges); blue = conversation and AI review; yellow = combining and governance; purple = continuation, outcome and explanation.
