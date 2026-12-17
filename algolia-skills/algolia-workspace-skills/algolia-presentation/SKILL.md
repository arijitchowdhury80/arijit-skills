---
name: algolia-presentation
description: "Create Algolia-branded HTML presentation decks with speaker notes, live brand tokens, and keyboard navigation. Use when building a presentation, deck, or slides for Algolia, e.g. 'build a deck on X', 'make a presentation for the customer', 'create slides for the pitch', 'put together a keynote on Y'."
---

# Algolia Branded Presentation Deck

Build a self-contained HTML slide deck that follows the classic Algolia narrative arc (outline,
title, agenda, problem, solution, proof, technical detail, CTA, speaker notes, brand check) and
renders every slide from live brand tokens rather than hardcoded colors or type. One file, no
build step, opens directly in a browser and prints cleanly to PDF.

**Skill name:** algolia-presentation (part of the `algolia-workspace` plugin; merges the standalone
`algolia-deck` process with the plugin's config-driven brand and voice layer).

---

## STYLING DIRECTION: placeholder, pending design session with Arijit

The exact visual system for decks is an open decision. This skill ships with a working default so
it produces real output today, but treat the following as provisional until that session happens:

- **Provisional (will likely change):** the slide layout system (how title/body/visual are
  arranged inside a `<section>`), the type scale used specifically for decks (current default
  borrows the `marketing` theme's fluid clamp scale), and the background treatment per slide type
  (current default: kelly blue for title and CTA slides, white for content, matching the older
  `algolia-deck` rule rather than the full four-background system in `layout-patterns.md`).
- **Locked, not open for revision here:** brand colors sourced from `brand/` (or the configured
  `brand_core_path`), Sora typography at weights 300/400/600 only, the product naming rules in
  `product-names.md`, and the approved-stats-only rule. These come from the shared brand core, not
  from this skill, so they hold regardless of how the deck layout itself evolves.

Build every deck against the locked rules. Do not treat the provisional defaults below as final;
flag to Arijit that the deck layout is still a placeholder if he asks about the visual system.

---

## Input

- Presentation topic and objective.
- Target audience (customer, prospect, internal, partner, executive, developer).
- Desired slide count (recommended: 10-15 for external, 5-10 for internal).
- Key messages or talking points to incorporate.
- Any specific data, metrics, or customer examples to include.

---

## Brand and voice sourcing (config layer)

Read these fresh on every build. Never cache values across builds and never carry over a color,
font, stat, or voice rule remembered from a previous session or from training data.

**Theme: `marketing`.** Presentations are public-facing collateral, so they always use the
`marketing` theme, never `deliverable`.

Resolution order, same contract as every other skill in this plugin:

1. **Brand.** Check `brand_core_path` in `~/.config/algolia-workspace/config.json`. If set and the
   directory exists, read `colors_and_type.css` and `tokens.md` from there. Otherwise fall back to
   the plugin's bundled `brand/` directory (resolve relative to `$CLAUDE_PLUGIN_ROOT` when that
   variable is set, or relative to this file's own directory otherwise: two levels up from
   `skills/algolia-presentation/` to the plugin root, then into `brand/`).
2. **Voice.** Check `voice_path` in the same config file. If set and the file exists, load it as
   the voice for speaker notes and any prose on the slides. Otherwise fall back to the plugin's
   bundled `config/house-voice.md` placeholder (clear, concise, no hype, no em-dashes).
3. **Writing SOP.** Check `writing_sop_path` the same way, falling back to the bundled
   `config/writing-defaults.md` when unset.

An absent `config.json`, an empty `{}`, or any subset of these keys are all valid; unset keys fall
back to the bundled defaults. Do not skip this resolution step because a previous build in the same
session already loaded these files; read them again for this build.

---

## Process

1. **Outline structure.** Create a narrative arc: opening hook, problem framing, solution
   positioning, proof points, call to action. Map each section to a slide count allocation that
   fits the requested total.
2. **Title slide.** Presentation title, subtitle with date and presenter name. Kelly blue
   (`#0067F7`) background, white text, logo placement top-left per the clear-space rule in
   `tokens.md`.
3. **Agenda slide.** Three to five agenda items, numbered, sentence case. White background,
   `#000033` headings, `#2f3447` body text.
4. **Problem/challenge slides.** Frame the audience's pain point. Data callouts, short bullet
   points (maximum four per slide), one idea per slide.
5. **Solution slides.** Position Algolia's capability against the framed problem, naming products
   per `product-names.md`. Two-column layouts for before/after or feature/benefit pairs work well;
   describe any product screenshot or architecture diagram as a labeled placeholder rather than
   inventing an image.
6. **Proof point slides.** Customer logos (as text labels if no asset is available), quantified
   results pulled only from `approved-stats.md` with the citation shown on the slide, pull quotes
   from case studies.
7. **Technical detail slides.** Only if the audience is technical: code snippets or architecture
   description in the monospace stack (`JetBrains Mono`), on a white background.
8. **CTA slide.** One call to action, contact information, relevant links. Kelly blue background,
   white text, using the canonical CTA pair "Get started" / "Request demo" from
   `messaging-framework.md` when a generic close is appropriate.
9. **Speaker notes.** Write conversational speaker notes for every slide, 60-90 seconds of talk
   time each. Notes expand on the bullets; they never repeat them verbatim.
10. **Brand check.** Before finalizing, verify every rule in the Brand rules section below against
    the assembled deck. Fix and re-check rather than shipping a known violation.

---

## Output format

A single self-contained HTML file. No external build step, no separate CSS or JS file, no CDN
dependency beyond the Sora Google Fonts link already used by the brand tokens.

- **16:9 pages.** Each slide is one `<section class="slide">` sized to a 16:9 aspect ratio and
  centered in the viewport.
- **One `<section>` per slide**, in document order, with a `data-bg` attribute naming its
  background (`navy`, `kelly-blue`, `white`, or `gray`) so the four-background rule in
  `layout-patterns.md` is explicit and checkable.
- **Inline CSS built from live tokens.** Pull the `:root` custom properties straight from the
  brand core's `colors_and_type.css` (or the resolved `brand_core_path` equivalent) rather than
  retyping hex values. Import the Sora font link exactly as it appears in the brand core. Strip
  CSS comments out of that block before embedding it: the source file's comments are documentation
  for humans, not part of the token contract, and pulling them in verbatim can smuggle stray
  characters (an em-dash inside a comment, for one) into the deck's HTML output undetected. Values
  travel; comments do not.
- **Keyboard navigation.** Arrow-right/down (or space) advances a slide, arrow-left/up goes back.
  Implement with a small inline script; no external navigation library.
- **Print-to-PDF friendly.** Add a `@media print` block that forces every slide to its own page
  (`page-break-after: always`), full height, so printing the file to PDF from a browser produces
  one page per slide with no cropping.
- **Speaker notes travel with the file** as a hidden `<aside class="speaker-notes">` inside each
  section, toggleable on screen (for example with an `n` key binding) and excluded from the print
  layout by default.

Start from `assets/deck-shell.html` in this skill's directory: it is the skeleton with the nav
script and print rules already wired, plus two placeholders, `{{TOKENS_CSS}}` and `{{SLIDES}}`,
that get replaced with the live token block and the assembled slide markup for this build.

---

## Brand rules

**Read `../../brand/` (or the resolved `brand_core_path`) before generating.** `tokens.md`,
`approved-stats.md`, `product-names.md`, and `messaging-framework.md` are the source of truth for
color, typography, statistics, product naming, and voice. Do not rely on brand values remembered
from anywhere else or from an earlier build in this session; Algolia's brand moved in 2026.

- **Color, theme `marketing` only.** Xenon Blue `#0067F7` for CTAs, accents, and the four approved
  section backgrounds (navy, kelly blue, white, gray); `#000033` ink for headlines on light
  backgrounds; `#2f3447` for body text on light backgrounds. **No purple accent** (`#5468FF`) in
  any slide. That color belongs to the `deliverable` theme only and never appears in marketing
  collateral like a deck.
- **Typography.** Sora, weights 300/400/600 only. No italics, no heavier weights, no substitute
  font (never Inter, Roboto, DM Sans, Arial, or a system font, even though Inter appears elsewhere
  on algolia.com as site chrome).
- **Stats.** Only figures listed in `approved-stats.md`, each with its citation shown on the slide
  or in the adjacent speaker note. Never round, embellish, or combine two approved figures into a
  derived third. Customer-specific results need that customer's written approval and are
  attributed to the customer, not to Algolia.
- **Product names.** Exactly as written in `product-names.md`. Never resurrect a retired name
  (`Algolia Places`, `Algolia Recommend`, `Algolia Crawler`, `Algolia AI Search`,
  `Algolia NeuralSearch`, `DocSearch` outside the open-source docs project). Never prefix every
  mention with "Algolia"; "Agent Studio" alone is correct after first mention.
- **Voice.** Write slide copy and speaker notes in the voice resolved from `voice_path` (or the
  bundled house-voice placeholder). Confident, clear, technically credible. Algolia *enables,
  provides, powers, delivers*; it never *thinks, believes, feels,* or *wants*. Never name a
  competitor in customer-facing slides.
- **No em-dashes anywhere** in slide copy or speaker notes, in the placeholder house voice and in
  any configured voice or Writing SOP.
- **Editorial standards.** Sentence case headings, Oxford comma, numbers under 10 spelled out, no
  periods on single-line bullets, maximum four bullets per slide.

Validate the finished deck against every rule above before calling the build done. If a violation
is found, fix it in the deck and re-check rather than noting it as a known issue.
