# Arijit Skills · v3.2

**45 skills · one instance each, linked, never copied**

A suite of portable AI skills for Claude Code, Codex, Hermes, and related agent runtimes. General, engineering and DJ skills: prompt shaping, visual explanation, learning from media, knowledge capture, and a build-review-validate loop for code. Skills from Arijit's time at Algolia are archived in `algolia-skills/`.

---

## Featured Documentation

### Sketch Explainer

Professional hand-drawn explainers for business and technical audiences, with semantic color systems, executive restraint, exact brand assets, cross-asset visual consistency, and baseline-safe revisions.

**[Open the complete Sketch Explainer guide →](skills/general-skills/sketch-explainer/README.md)**

| Personalized concierge engagement | Three-judge quality framework |
|---|---|
| [![Personalized concierge engagement](skills/general-skills/sketch-explainer/examples/how-personalized-concierge-engagement-works.png)](skills/general-skills/sketch-explainer/examples/how-personalized-concierge-engagement-works.png) | [![Three-judge quality framework](skills/general-skills/sketch-explainer/examples/how-judges-work.png)](skills/general-skills/sketch-explainer/examples/how-judges-work.png) |

---

## Quick Install

```bash
git clone https://github.com/arijitchowdhury80/arijit-skills.git
cd arijit-skills
chmod +x install.sh && ./install.sh
```

The installer links every skill into `~/.claude/skills/` (symlinks, not copies, so this repository stays the one instance of each skill).

To use Learn from Media, link it rather than copying it, then build its Python environment inside the skill folder (`.venv/` is gitignored):

```bash
ln -s "$PWD/skills/general-skills/learn-from-media" ~/.claude/skills/learn-from-media
cd skills/general-skills/learn-from-media && uv venv --python 3.12 && uv pip sync requirements.txt
```

---

## Folder Structure

```
skills/                      ← installed (linked) by install.sh
├── (standalone)/               1 skill
├── dj-skills/                  6 skills
├── engineering-skills/        22 skills
├── general-skills/            16 skills
algolia-skills/              ← archived from Arijit's time at Algolia; not installed
```

The installer links each skill folder into `~/.claude/skills/`; the group folders are for organisation only. Private values (hosts, keys) are read from `~/.config/arijit-skills/local.env`; see `local.env.example`.

---

## Standalone skills

| Skill | Purpose |
|---|---|
| `detect-search` | Use when asked to identify, detect, or check what search platform a website uses — 'what search does X.com use', 'is this site on Algolia', 'detect their search vendor', 'scan these URLs for search te… |

---

## `dj-skills/`: DJ studio

| Skill | Purpose |
|---|---|
| `dj-studio-mashup-workflow` | Build and iterate editable mashups inside DJ.Studio using recorded Ragoza techniques. |
| `dj-studio-phrase-transitions` | Edit phrase timing, pickups, loops, stem transitions and effects inside DJ.Studio using Ragoza techniques. |
| `dj-studio-stem-arranging` | Arrange vocals, drums, bass and melodic stems inside DJ.Studio from Ragoza tutorial techniques, including stem copies, role swaps and local bleed repair. |
| `fixing-beat-grid` | Natural-timing DJ.Studio beatgrid preparation with fixed CLI components and fail-closed evidence checks. |
| `mixin-key-cleanup` | Analyze music in Mixed In Key and clean filenames, title, artist and release-year metadata in authorized tracks or batches, with recoverable edits and verification of audio and library links. |
| `rekordbox-device-import` | Prepare and verify importing a Rekordbox device-export folder containing Contents and PIONEER into the desktop collection, preserving playlist order and DJ metadata. |

---

## `engineering-skills/`: Engineering: build, review and validate

| Skill | Purpose |
|---|---|
| `code-auditor` | Use to audit code health, quality, structure, versioning, and best-practice compliance across one or every active codebase — detecting drift from the housekeeping SOP and reporting findings back to th… |
| `code-review` | Use when completing tasks, implementing major features, or before merging — covers the full review lifecycle: when to trigger, how to run the review (internal subagent or automated PR bot), and how to… |
| `code-validator` | Use when the user wants to validate, check, review, or audit implementation code against coding standards — 'validate my code', 'check this code', 'run code-validator', 'is this up to standards', 'rev… |
| `development-loop` | Use whenever asked to build a feature, add functionality, fix a bug, refactor, or ship any code change — not just prod-bound work. |
| [`diagram-builder`](skills/engineering-skills/diagram-builder/README.md) | Use when the user wants a visual diagram — workflow, system architecture, or concept map — output as an Excalidraw JSON file. |
| `feature-builder` | Use when the user wants to build a complete feature requiring BOTH a backend service/API AND a frontend UI — 'build a [feature] with an API and a [page/form/UI]', 'create a [feature] — I need the serv… |
| `frontend-builder` | ALWAYS use this skill (not frontend-design directly) when asked to build any frontend page, component, dashboard, UI, React component, landing page, settings page, admin panel, data table, or report v… |
| `grill-me` | Use when the user wants to be GRILLED, pressure-tested, or challenged on an idea, plan, product, decision, argument, or research direction BEFORE committing to it. |
| `module-builder` | Use when the user asks to build, create, or implement a backend service, module, engine, API, pipeline, processor, or any backend-only artifact — microservices, data pipelines, authentication services… |
| `repo-hygiene` | Systematic, safety-gated cleanup of junk and residual files in a repository - Finder/.DS_Store debris, __pycache__, build output, stale run evidence, orphaned screenshots, gitignored accumulation. |
| `report-designer` | Use when producing audit reports, leave-behinds, or narrative deliverables that require magazine-style editorial layout with serif typography and structured reading flow. |
| `root-cause-sweep` | Close a bug at the class level, not the instance. |
| `skill-verifier` | Use before installing any external GitHub repo or AI agent skill — runs Cisco Skill Scanner, Snyk Agent Scan, and a Codex deep review as a security gate. |
| `strategy-planner` | Use when making a product-level direction decision — what to build, for whom, and why — producing a 9-section Strategy Canvas (FULL, default) or Lean Canvas (QUICK, for unvalidated hypotheses). |
| `test-validator` | Use when test files have already been written and need validation against TestingSOPs — after the TDD RED phase, during code review, or before marking a module done. |
| `theme-clean` | Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). |
| `theme-dashboard` | Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). |
| `theme-enterprise` | Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). |
| `theme-professional` | Internal sub-skill loaded by frontend-builder at aesthetic selection (Step 7). |
| `ui-architect` | Use when designing the frontend architecture for a LENS page — producing component hierarchy, routing, state management, design tokens, and ASCII wireframes as a vaulted architecture document. |
| `ui-validator` | Use when frontend components or UI have already been built and need validation against UIUXDesignSOP — after building UI, during design review, or before shipping. |
| `writing-validator` | Use when written prose has already been drafted and needs validation against WritingSOPs — audit reports, documentation, email copy, or any deliverable before it ships. |

---

## `general-skills/`: General tools

| Skill | Purpose |
|---|---|
| `ai-judge-cli` | Use when you need to SCORE a single answer (or a few panels of answers) for quality AND grounding by RUNNING the judge from the command line — not by writing code. |
| `ai-judge` | Use when you need to score, grade, or compare LLM-generated answers or content for quality AND grounding (catching hallucination / unsupported claims) with a reproducible, provider-agnostic judge — e.… |
| `artifact-design-arijit` | Arijit's personal design layer for Artifacts / HTML deliverables. |
| `autocorrect-loop` | Use when you want to iteratively and automatically optimize a system's config or prompt against an eval metric — keeping only changes that measurably improve quality without regressing grounding — e.g… |
| `checkpoint` | Persist project work locally, into the Obsidian wiki and project tracker, and to an existing Git remote; verify results and optionally resume in a fresh task. |
| [`cost`](skills/general-skills/cost/README.md) | Use when the user wants to see their Codex session token usage or API cost computed from local .jsonl files (e.g., 'how much have I spent today', 'show usage for last 7 days'). |
| `homes-agent-collection` | Collect, audit, or refresh a ZIP-based Homes.com real-estate agent dataset using browser automation, preserving raw evidence, deduplicating profiles, and reporting coverage. |
| [`learn-from-media`](skills/general-skills/learn-from-media/README.md) | Learn from YouTube Shorts, multi-hour YouTube videos, local recordings, transcripts, or Instagram references. |
| `linkedin-carousel` | Turn a blog post, essay, or long-form idea into a LinkedIn carousel (PDF document post) in Arijit's "Fresh Editorial" brand system, plus the accompanying LinkedIn caption. |
| `project-tracker` | Use to synthesize the running session logs, memory, and vault project wikis into an up-to-date cross-project status tracker — one-pager per project (what / value prop / customer / benefits / progress)… |
| `prompt-shaper` | Use when the user sends a large unstructured stream-of-consciousness message, multi-paragraph rambling, dictation-style text, mixed topics and asides in one blob, or when a hook flags LARGE UNSTRUCTUR… |
| `record-knowledge` | ALWAYS invoke when the user says 'record this', 'record-knowledge new', 'ingest', 'create a wiki', 'initialize a project wiki', 'log a build step', or 'capture this decision'. |
| [`scout`](skills/general-skills/scout/README.md) | Use Scout to scrape, crawl, extract, screenshot, or prepare Algolia-ready product records from public websites. |
| [`sketch-explainer`](skills/general-skills/sketch-explainer/README.md) | Makes hand-drawn explainer diagrams (watercolour-and-ink, executive-ready) that show how a system, process, decision or idea works, for business and technical readers. |
| `source-command-scout` | Migrated source command `scout` |
| `source-command-session` | Migrated source command `session` |

---

## Archived: `algolia-skills/`

The Algolia audit pipeline, branding, data-enrichment, workspace and partner skills from Arijit's time at Algolia. Kept for history, not installed. See [algolia-skills/README.md](algolia-skills/README.md).

---

## Prerequisites

```bash
node --version    # 18+
deno --version    # 1.4+
```

For Learn from Media, use Python 3.12, FFmpeg and ffprobe; see its README.

---

## License

Personal and internal agent skills. Review each skill's README and dependencies before external use.
Built with Claude Code · updated 2026-12-16
