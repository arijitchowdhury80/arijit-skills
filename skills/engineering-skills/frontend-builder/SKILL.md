---
name: frontend-builder
description: "ALWAYS use this skill (not frontend-design directly) when asked to build any frontend page, component, dashboard, UI, React component, landing page, settings page, admin panel, data table, or report view. Triggers on: 'build a [page/dashboard/component]', 'create a [UI]', 'I need a [landing page/settings page/admin panel/data table]', any UI build with no new backend required. Design thinking before coding, scaled to the build: full workspace artifacts for a new page or app, an inline plan for a small component or tweak. Restyling or reshaping existing UI routes to frontend-design:frontend-design; new builds come here. Do NOT use when both backend + frontend are being built together — route that to development-loop (house build routing)."
user-invocable: true
---

# Build Frontend Workflow

You are building a frontend interface: **$ARGUMENTS**

## Size the work first

Two tiers. Pick by what the request is, not by how thorough you want to appear:

**LARGE** — a new page, a new app, a full dashboard, or a complex component: many elements, states, or sections.
**SMALL** — a tweak, a single simple component, or a change touching fewer than ~5 elements.

| What | LARGE | SMALL |
|---|---|---|
| Plan | Design thinking file: `docs/workspace/{feature}/XX-design-thinking.md` | Inline plan: a few sentences, no mandatory disk files |
| Constraints | Pulled to `docs/workspace/{feature}/07b-uiux-constraints.md` | Pulled and stated inline |
| Resume point | `_status.md` in the workspace folder | Not needed |
| Verification | Browser test + ui-validator | ui-validator, plus a look at the running surface if one exists |

If a SMALL build grows past its tier mid-flight, upgrade it to LARGE rather than squeezing.

## Outcome gates

Four gates decide whether the work is done. How you reach each one is yours.

1. **Design intent understood before building.** Name the mental model the user is carrying and what would confuse them. LARGE writes this into the design-thinking file; SMALL says it in a sentence or two before any code.
2. **SOP constraints pulled before coding.** Read the UI/UX SOP (chain below) and state the constraints that bind THIS build. A constraint that conflicts with a design decision gets raised now, not after coding.
3. **ui-validator run before claiming done.** **Actually invoke the `ui-validator` skill (via the Skill tool) and get a pass.** An inline self-check does NOT substitute for it — that "I already validated inline" feeling is exactly the bypass that keeps ui-validator dormant while UI ships unchecked. Not done until the skill has run and returned pass.
4. **Honest failure handling.** If the same UI approach fails twice consecutively — same test failure, same visual regression, same browser error — stop. Do not attempt a third variant. Write a failure report (what was tried, what failed, what is needed) and surface to the user before continuing.

---

## Design thinking (LARGE writes the file; SMALL keeps question 1)

The design-thinking file answers six questions. SMALL builds answer question 1 inline (gate 1) and pull in the others when they plainly bear on the change.

### 1. Mental model
What metaphor is the user carrying?
- "Dashboard" = cards, metrics, at-a-glance status
- "Report" = narrative flow with evidence
- "Inbox" = list with actions
- "Settings" = grouped toggles and saves
- "Wizard" = step-by-step guided flow

Write: the dominant mental model, what the user expects to see, what would confuse them.

### 2. Information architecture
Map every piece of content to an emphasis tier:

| Tier | Rule | Visual Treatment |
|------|------|-----------------|
| **Hero** | Max 1 per section. The single most important thing. | Largest, most prominent, impossible to miss |
| **Primary** | 2-3 things the user came here for. | Clear, prominent, easy to scan |
| **Secondary** | Supporting context for primary content. | Present but visually subordinate |
| **Supporting** | Metadata, timestamps, help links. | Smallest, least prominent |

Write: tier assignment for every content element. Flag any tier inflation.

### 3. Interaction flow
- The 3 most common actions (must be effortless: 1-2 clicks, obvious)
- The happy path, as a numbered sequence
- Where the user goes after the primary action (no dead ends)
- Empty state, loading state, error state

### 4. Cognitive load budget
Count distinct information chunks visible simultaneously (each card, table, metric, or nav section = 1 chunk). Over 5: split into tabs, collapse into accordions, or paginate, and state the reduction strategy.

### 5. Emotional journey
What should the user feel at each step, and which components carry that weight? Example: audit report = concern -> confidence -> urgency.

### 6. Pre-mortem
Tigers (real UI risks): looks "generic AI" (default gray, no identity); information overload on first view; key action hidden or ambiguous; breaks at 375px; fails accessibility (contrast, keyboard, labels); dark mode breaks. Give each tiger a mitigation.

Elephants (unspoken concerns): nobody has tested this on a real user; the design matches a spec that may itself be wrong; the page loads too slowly.

---

## Aesthetic selection

Based on the design thinking, choose one:

| Aesthetic | Best For | Key Traits |
|-----------|---------|------------|
| `theme-dashboard` | Data views, monitoring, analytics | Dark theme, IBM Plex Sans, glass panels, modular grid |
| `theme-enterprise` | Enterprise UIs, workflow tools | High-contrast, Ubuntu/Oswald, warm cream surface |
| `report-designer` | Reports, leave-behinds, narrative | Serif/Gelasio, magazine layout, content-focused |
| `theme-clean` | Simple tools, single-purpose | Roboto/Poppins, ample whitespace, minimal |
| `theme-professional` | Default fallback | Inter/Geist Sans, polished, balanced |

State which aesthetic and why. For the full token set, invoke the matching skill (`theme-dashboard`, `theme-enterprise`, `report-designer`, `theme-clean`, or `theme-professional`) to load it.

**Boundary:** when the work is UI inside an existing React app with its own conventions (a client codebase with established patterns), skip the theme table and follow the app's conventions instead. The app's internal consistency wins over a fresh aesthetic.

## SOP constraints (gate 2)

Before writing any code, read:

- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/UIUXDesignSOP/index.md`

Then read only the component files relevant to what you are building. State explicitly for THIS build:
- Emphasis tier rules that apply to the tier assignments
- Component constraints for the specific elements chosen
- Responsive breakpoint requirements (375px, 768px, 1024px, 1280px)
- Accessibility requirements (contrast, keyboard nav, touch targets, labels)
- Any constraint that conflicts with a design decision — raise it now, not after coding

LARGE writes this to `docs/workspace/{feature}/07b-uiux-constraints.md` before code exists; SMALL states it inline.

## Build

Invoke the `frontend-design:frontend-design` skill for implementation and apply the chosen aesthetic's tokens (fonts, colors, spacing) to the components it selects. Write real code.

Routing carve-out: restyling or modifying an existing design belongs to `frontend-design:frontend-design`, which specializes in reshaping existing UI; this workflow is for new builds.

**Vault protocol:** if a vault wiki was initialized for this project, invoke `record-knowledge` for an ADR when the aesthetic choice has downstream implications (e.g., establishes the design system for the whole product), and log a dev log entry at completion.

## Verify in the browser

Start the dev server (or open the running app) and check:
- Happy path works end-to-end
- Resize to 375px — nothing breaks
- Toggle dark mode — nothing invisible
- Keyboard-only navigation through the primary flow
- Edge cases: empty data, very long text, error states

Then close gate 3: invoke `ui-validator` and get a pass before calling the work done.

## CONTEXT COMPACTION SURVIVAL

LARGE builds write to disk as they go. If context compacts:
1. Read `docs/workspace/{feature}/_status.md`
2. Read the design-thinking and constraints files for completed decisions
3. Resume at the first gate not yet met

---

## Arijit hard constraint: no left-border accent bars (2026-08-20)

NEVER put a left-border accent bar (a colored vertical stripe, e.g. `border-left: 4px solid <color>`) on any card, callout, panel, quote, or block designed for Arijit. He rejects this treatment emphatically ("I hate these bars with passion"). When a block needs emphasis or separation, use a background tint, a bold colored lead-in label, spacing, or an evenly-weighted full border. Never a single colored edge stripe. This applies to HTML emails, artifacts, dashboards, decks, and every UI surface.
