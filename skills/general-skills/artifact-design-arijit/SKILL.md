---
name: artifact-design-arijit
description: "Arijit's personal design layer for Artifacts / HTML deliverables. Invoke ALONGSIDE the built-in artifact-design skill (not instead of it) whenever building an Artifact, HTML page, dashboard, deck, or email for Arijit — especially anything Algolia / work / customer-facing. Applies his house tokens (Sora + Algolia palette), the WritingSOPs copy rules, and reuse-first pointers on top of the built-in's fundamentals."
user-invocable: true
---

# Arijit's Artifact Design Layer

**What this is.** A thin override on top of the built-in `artifact-design` skill. The built-in owns the craft philosophy (calibrate treatment, avoid AI-generated defaults, pair type, let layout do spacing). This file adds only what's *Arijit-specific* and can't live in a shipped built-in: his house tokens, his copy rules, and where to reuse.

**Precedence (unchanged from built-in):** the user's words in the request → the project's existing design system (CLAUDE.md / tokens file / component styles) → **this house layer** → the built-in's generic choices. This layer never overrides an existing project system or an explicit ask.

---

## When to apply the house system vs. defer

Two modes. Decide from the artifact's audience, same split as [[tone-of-voice]]:

- **Work / Algolia / customer / partner / exec-facing** (reports, dashboards, decks, branded HTML emails, leave-behinds) → **apply the house tokens below.** This is the brand layer; consistency is the point.
- **Personal / editorial / one-off / experimental** (a game, a poster, a personal-project landing page, a thought-leadership piece) → **defer fully to the built-in's editorial process.** Do NOT force Algolia blue onto a personal artifact. The house palette is a work uniform, not a personal aesthetic.

When unsure which mode: it's work. Ask only if the audience is genuinely ambiguous.

---

## House tokens (work mode) — source of truth

Confirmed source: the Adobe OEM weekly report (`Adobe report/adobe-oem-dashboard/src/app/globals.css`). Reuse it; don't reinvent. This is the same visual identity [[tone-of-voice]] mandates for branded HTML emails — keep the two in sync.

**Relationship to the Algolia brand SSOT (added 2026-08-05).** Canonical Algolia brand data now lives
in `~/.claude/skills/algolia-core-assets/brand-core/` — approved stats, product names, messaging,
and two named token themes (`marketing` and `deliverable`). **Read that first for any Algolia-facing
artifact**, especially `approved-stats.md`. Never state an Algolia figure from memory: 17,000+
customers, 1.7 trillion searches, and 30 billion records are all retired and now fail brand-check.

The house tokens below are a `deliverable`-family variant tuned for these dashboards. They diverge
from the canonical `deliverable` theme on three values — headings `#000033` vs `#23263B`, body
`#36395A` vs `#23263B`, muted `#7778AF` vs `#6B7280`. The divergence is deliberate and preserved so
the Adobe OEM dashboard keeps rendering as shipped. For anything new and Algolia-facing, prefer the
canonical theme.

**Type**
- Display + body: **Sora**, weights **300 / 400 / 600**.
  > Corrected 2026-08-05: this previously listed 500 and 700. Algolia's brand spec ships Sora in
  > three styles only — 300 Light, 400 Regular, 600 SemiBold. No italics, nothing above 600.
  > Never Inter, Roboto, DM Sans, Arial, system fonts, or serif.
- CSP blocks font CDNs in Artifacts — do NOT `@import` or `<link>` the Google Fonts URL (silent fallback). Inline Sora as a `@font-face` data URI, or fall back cleanly to the stack below.
- Fallback stack: `'Sora', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`

**Color**
```
--algolia-blue:  #0067F7;   /* accent, active states, links */
--algolia-navy:  #23263B;   /* headers / dark surfaces — RETIRED for new work; see brand-core/tokens.json */
--text-heading:  #000033;   /* headings, emphasis numbers */
--text-primary:  #36395A;   /* body text */
--text-muted:    #7778AF;   /* secondary / sub text — RETIRED for new work; see brand-core/tokens.json */
--status-red:    #dc2626;   /* alerts / warnings ONLY — never decorative */
```
Semantic status color (good / warn / critical) is separate from the accent and does not count as the accent. Spend boldness on Algolia blue in one place; keep the rest quiet.

**Type scale cues**
- Headings 600–700 weight.
- KPI / hero numbers: large, tight letter-spacing (`-1px`), `font-variant-numeric: tabular-nums` wherever digits align in columns.
- Body 14–16px / 400.
- Labels / tags: 11–13px / 600, UPPERCASE, letter-spacing for a crisp executive feel.

---

## Copy rules inside artifacts (both modes)

Words in the artifact obey the WritingSOPs — the built-in's "writing the copy" section, sharpened to Arijit's hard rules. Read the live SOP if editing substantial copy: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/WritingSOPs.md`.

- **No em-dashes** in any user-facing artifact copy. Period, comma, colon, or new sentence instead. (User-facing = FAIL, same bar as [[writing-validator]].)
- **No AI tells**: no "not just X, it's Y", no "Furthermore/Moreover/Notably" openers, no unearned rule-of-three, no "it's important to note".
- **Concrete over abstract**: every claim in the artifact carries a real number, name, or date within two sentences. No naked stats — provenance on every data point (guardrail #5).
- **Named over generic**: real customers, real figures, real dates.
- **Active voice**, short sentences default.

---

## Reuse-first (guardrail #7)

Before hand-rolling tokens or components, check in order:
1. The current project's CLAUDE.md / tokens / theme / existing components.
2. The Adobe OEM dashboard globals.css (the canonical house system).
3. Sibling projects via vault `Projects/AI-OS/My-Projects.md`.
State what you reused vs. built.

---

## Done-means-live (guardrail #1)

An Artifact isn't "done" until rendered and the actual surface checked after the final edit: fonts resolved (not silent fallback), no horizontal body scroll, focus states visible, numbers aligned. Name the surface and the check when claiming completion.

## Keep this sharp
When Arijit edits an artifact you produced, treat his edits as ground truth and fold any new house rule back into this file. Don't start a competing doc. Related: [[tone-of-voice]], [[writing-validator]].


## Arijit hard constraint: no left-border accent bars (2026-08-20)

NEVER put a left-border accent bar (a colored vertical stripe, e.g. `border-left: 4px solid <color>`) on any card, callout, panel, quote, or block designed for Arijit. He rejects this treatment emphatically ("I hate these bars with passion"). When a block needs emphasis or separation, use a background tint, a bold colored lead-in label, spacing, or an evenly-weighted full border. Never a single colored edge stripe. This applies to HTML emails, artifacts, dashboards, decks, and every UI surface.
