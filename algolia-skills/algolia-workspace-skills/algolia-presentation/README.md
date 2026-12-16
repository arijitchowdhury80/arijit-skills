# algolia-presentation (skill)

Builds a self-contained, Algolia-branded HTML slide deck: one file, 16:9 slides, keyboard
navigation, speaker notes, and print-to-PDF output. Merges the narrative structure of the older
standalone `algolia-deck` skill with this plugin's config-driven brand and voice layer, so decks
stay in sync with the live brand core instead of a copy pasted into the skill body.

See `SKILL.md` in this directory for the full process and brand rules, and
`assets/deck-shell.html` for the HTML skeleton every deck is built from.

## Purpose

- Turns a topic, audience, and slide count into a full deck: title, agenda, problem, solution,
  proof points, optional technical detail, call to action, and speaker notes for every slide.
- Reads brand tokens (`colors_and_type.css`, `tokens.md`) and voice (`voice_path`, or the bundled
  house voice) fresh on every build through the same config-layer contract as the rest of this
  plugin, never from a cached or remembered copy.
- Enforces the `marketing` theme: Nebula Blue, no purple accent, Sora only, approved stats only,
  current product names only, no em-dashes.

## Status: styling direction pending

The slide layout system, deck-specific type scale, and per-slide-type background treatment are an
open decision for a future design session with Arijit. The bundled `assets/deck-shell.html`
skeleton is a working placeholder, not the final visual system. Brand colors, Sora typography,
product naming, and the approved-stats rule are locked regardless of how that session resolves the
layout question.

## Key files

- `SKILL.md`: the process, the brand and voice resolution order, and the output format contract.
- `assets/deck-shell.html`: the HTML shell. Contains `{{TOKENS_CSS}}` and `{{SLIDES}}` placeholders
  that get replaced with the live token block and the assembled slide markup for a given build.

## Config touchpoints

- `~/.config/algolia-workspace/config.json`: optional `brand_core_path`, `voice_path`, and
  `writing_sop_path` keys, same contract as every other skill in this plugin. See the root
  `CONFIGURATION.md`.
- Bundled fallback brand directory: `algolia-workspace/brand/` (two levels up from this skill's
  directory, or `$CLAUDE_PLUGIN_ROOT/brand/` when that variable is set).

## Links

- Root `README.md`, `INSTALL.md`, `USAGE.md`, `CONFIGURATION.md`, `SECURITY.md`.
- `algolia-workspace/brand/`: the bundled brand core this skill reads by default.
