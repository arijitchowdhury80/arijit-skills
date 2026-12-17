# Writing migration manifest

Where every normative rule from the four sources lands. Disposition is one of: **port** (into the
voice profile or the skill method), **owner** (stays with the medium formatter, e.g. email HTML), or
**retire** (superseded, with reason). No source rule is deleted until it has a row here. Retirement
needs Arijit's explicit yes. Historical samples stay separate from executable rules.

Status legend: DONE (captured in this build) · TODO (port during email-skill wiring).

Reconciliation (2026-08-22): `config/voice-profile.arijit.json` is now FILLED (v1). So the Source 1 rows
whose destination is the voice profile (registers, email types A-F with audience, personality markers,
R1 compression, type-D prerequisites, closers, typo handling, lexical avoid, no-left-border, sign-offs,
imperfection budget) are DONE at v1 and will sharpen from real sent-mail edits. The rows still genuinely
open are: the Source 3 email-formatter items and the `--draft`-only negative test, the Source 2
long-form/technical/AI-tell/acceptance-gate detail, and the formal writer-result block schema. Do NOT
retire tone-of-voice or WritingSOPs until those are DONE with tests.

## Source 1: tone-of-voice/skill.md
| Rule / section | Disposition | Where | Status |
|---|---|---|---|
| Executive voice fundamentals (BLUF, 5-second scan, one spine, result-first) | port | SKILL.md method + voice profile `registers` | DONE |
| Three registers (R1, R2a/2b, R3) | port | voice profile `registers` | DONE (schema) / TODO (fill Arijit's data) |
| Email types A-F + confirmed samples | port | voice profile `email_types`; A-C external, D-F internal | DONE (schema) / TODO (fill) |
| Personality markers (dry wit, sarcasm, challenge the reader) | port | voice profile `registers.guidance` | TODO |
| Register 1 compression rules (don't restate known context, keep the rationale) | port | voice profile R1 guidance | TODO |
| Educate-then-Ask pattern (background block + question block) | owner (email) + port narrative | email formatter owns the two-tone blocks | TODO |
| Type D prerequisite questions (personal history, favored option) | port | voice profile D guidance | TODO |
| Closer vocabulary + brief apology rule | port | voice profile `lexical.closers` | TODO |
| Typo handling (offer fix once; his sent version is ground truth) | port | voice profile `imperfection_budget` | TODO |
| Language rules (filler bans, salesy-intensifier bans, contractions, fragments) | port | universal hard rules + voice `lexical.avoid` | DONE (hard rules) / TODO (lexical) |
| Signature: fetch live, insert verbatim, first-name line | owner (email formatter) | email skill | TODO |
| No-left-border rule + sign-off style | port | voice profile `personal_format_prefs` / `sign_offs` | TODO |
| Visual identity + mobile-responsiveness checklist for HTML email | owner (email formatter) | email skill | TODO |
| Feedback-learning loop (update in place from sent mail; his version outranks) | port | this manifest's maintenance note (below) | DONE |
| Load document-format rules for docs/decks | owner (doc/deck formatter) | doc/deck skills | TODO |
| algolia-brand-check as an independent gate | owner (formatter pre-send gate) | email/deck skills | TODO |
| Saved-artifact + pixel verification | owner (formatter) | email/deck skills | TODO |

## Source 2: vault WritingSOPs.md
| Rule / section | Disposition | Where | Status |
|---|---|---|---|
| North Star (authentic, logical, emotional, targeted) | port | SKILL.md method | TODO |
| Hard Rule 0 (respect expert readers, peer-to-peer) | port | universal hard rules | TODO |
| No em-dashes (universal) | port | universal hard rules | DONE |
| Banned AI-tell inventory (full list) | port | universal hard rules | TODO |
| Concrete grounding within two sentences; named over generic | port | method | TODO |
| Active voice (with exceptions); tight sentences (when length earns it) | port | universal hard rules | DONE (base) / TODO (exceptions) |
| Through-line, pyramid/answer-first, earned endings | port | method | DONE |
| Per-type hook budgets | port | long-form method | TODO |
| Long-form methodology (cold open, question engine, coined frameworks, evidence density) | port | long-form method | DONE (outline) / TODO (detail) |
| Technical Specification Writing (build-goal through-line, Validation Risk Surface) | port | method (technical mode) | TODO |
| Document / Deliverable Format Pattern | owner (doc formatter) | arijit-doc-format / doc skill | TODO |
| Pre-ship test gate + AI-assisted-writing gates (read aloud, rewrite open/close) | port | acceptance matrix | TODO |

## Source 3: plugin algolia-workspace-email pipeline (consumer-side)
| Rule | Disposition | Where | Status |
|---|---|---|---|
| Config fallback + live brand-token resolution | owner (email formatter) | renamed algolia-workspace-email | TODO |
| Live signature fetch + selection | owner (email formatter) | email skill | TODO |
| HTML shell, mobile rules, escaping | owner (email formatter) | email skill | TODO |
| Real-send branch (drop --draft after approval) | **retire** (violates draft-only) | removed; negative test rejects any Gmail cmd without --draft | TODO |

## Source 4: plugin CLAUDE.md safety policy
| Rule | Disposition | Where | Status |
|---|---|---|---|
| Never send email; Gmail Drafts only | port | precedence-1 safety (SKILL.md) | DONE |
| No calendar write / git commit without explicit approval | port | precedence-1 safety | DONE |
| Nothing outbound autonomous | port | pure-leaf boundary | DONE |

## Maintenance note (ported from tone-of-voice)
When Arijit supplies his own edited version after a draft, that version is ground truth: update the
voice profile in place, never start a competing copy. Log the correction pattern here or in the profile.

## Added after this manifest was first written (2026-10-05)
`tone-of-voice` and the email and scheduler skills gained rules after 2026-08-22 that had no row here.
Under this file's own rule (no source rule is retired or lost without a row), they are recorded now.

| Rule / section | Disposition | Where | Status |
|---|---|---|---|
| Header logo, "mandatory" (tone-of-voice Logo rule) | retire (Arijit's explicit yes, 2026-10-05: Gmail distorts the image however it is embedded) | email skill ships no header logo; tone-of-voice Logo rule rewritten to say so | DONE |
| Confirmed correction 2026-10-01: positive does not mean hype; mirror the sender's register; flat acknowledgment; agreement through a next step | port | voice profile R1 guidance + `lexical.avoid` (absolutely, excited, let's do this) | DONE |
| Internal stays internal (never narrate Algolia prep, alignment or who is checking with whom to a customer or partner) | port | voice profile R1 guidance | DONE |
| Availability block: PROPOSED TIMES card (locked 2026-08-25), single timezone | owner (scheduler `render_email_slots.py`) | scheduler SKILL.md B7; this skill writes the sentences around it | DONE (renderer + tests) |
| Availability across time zones: table, one column per zone (approved 2026-10-02) | owner (scheduler) + port the sentence guidance | voice profile email type A guidance; scheduler B7 variant | DONE (renderer + tests: `render_email_slots.py --zones`) |

