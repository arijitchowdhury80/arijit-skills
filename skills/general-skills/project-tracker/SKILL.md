---
name: project-tracker
description: Use to synthesize the running session logs, memory, and vault project wikis into an up-to-date cross-project status tracker — one-pager per project (what / value prop / customer / benefits / progress) plus a dated progress log. Run at session end, at /persist, or on a schedule to keep learning Arijit's project portfolio. Writes to a project-tracker memory file AND the vault "My Projects" doc under ArijitOS. This is the data source for the future "My OS" project-tracker component. Invoke when the user says "update the project tracker", "sync my projects", "log project status", or periodically without being asked at logical checkpoints.
---

# Project Tracker

Keep a durable, cross-thread record of how every one of Arijit's projects is doing, so the assistant learns the portfolio over time instead of re-discovering it each session. This is the seed of the **My OS** project-tracker component.

## Why this exists (the problem it solves)

`SESSION.md` is a *single-thread* running log and it gets **overwritten** whenever a different work thread runs (the artifacts thread and the login thread clobber each other's SESSION.md). So no single file is a reliable cross-project history. This skill maintains that history in two durable places that do NOT get clobbered:

1. **Memory** — `project-tracker-status.md` in the current project's memory dir (machine-readable, recalled across sessions).
2. **Vault** — `Projects/AI-OS/My-Projects.md` (human-facing cross-project tracker under the self-model / "My OS" space).

Both are **append-and-update**: never delete history, always add a dated progress entry.

## When to run

- At session end / `/persist` / `/handoff` (sweep what changed this session into the tracker).
- On a schedule for the "periodic" behaviour Arijit asked for: wire via `/loop` (e.g. `/loop 6h /project-tracker`) or a cron routine. Do NOT auto-schedule without asking — that is a standing automation and needs his OK.
- Whenever a project ships something, hits a milestone, or a status materially changes.

## Inputs to read (ground every claim — never invent)

1. The active repo's `SESSION.md` (this thread's current state) — treat as *one* thread's view, possibly stale for other projects.
2. This project's memory: `MEMORY.md` index + `project-*` / `feedback-*` files.
3. The vault project wikis: `Projects/*/index.md`, `wiki/overview.md`, `wiki/dev-log.md` tail, `log.md` tail. Vault base:
   `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/`
4. Recent git log of the repos you can reach (`git -C <repo> log --oneline -15`) for "what was done in each release".

For a portfolio-wide refresh, dispatch ONE subagent — inheriting the session model (Arijit's standing call: subagents never downgrade tiers; route per the current table in `~/.claude/rules/model-economics.md`) — to read the 8 project wikis and return grounded one-pagers, so you don't blow context. For a single-project bump after a session, do it inline.

## The synthesis (per project)

For each project produce / update:

- **What it is** — one plain sentence.
- **Value proposition** — the core "why it matters".
- **Customer / who it's for** — the actual user.
- **Key benefits** — 1-3 grounded points.
- **Stage & health** — e.g. `shipping` / `in build` / `blocked` / `paused` / `idea`; health = on-track / at-risk / stalled, with the reason.
- **What changed recently** — dated, sourced (commit hash, session, or vault log date).
- **Next** — the immediate next action or the blocker.

Grounding rules (inherited from Arijit's standards): no fabrication (unknown stays "unknown"), no naked numbers (cite the source), no em dashes in prose.

## Outputs (write both)

### 1. Vault `Projects/AI-OS/My-Projects.md`
- Header with `> Last synthesized: <date>`.
- **Portfolio at a glance** table: Project | What | Stage | Health | Last activity.
- **One-pagers** section: one block per project (the fields above). Update the project's existing block IN PLACE — never append a second block for a project that already has one.
- **Progress log**: `- <date>: <project> — <what changed> (<source>)`. Exactly one line per entry, appended. Rewrite no prior line; when entries age past ~30 days, rotate them (see Discipline).
- Link each project block to its own vault wiki `[[Projects/<name>/index]]`.

### 2. Memory `project-tracker-status.md`
- Condensed current status per project (stage + health + one-line + next + last-activity date).
- Add/update the one-line pointer in `MEMORY.md`.

## Commit-coupled updates (do this every significant commit)

Every git commit that lands significant work already has a release-log message (what was done). **Take those same notes and append them to the tracker's progress log** as a human-readable one-liner: `- <date>: <project> — <what changed> (<commit hash>)`. The commit message and the tracker entry stay in lockstep. This is what gives the dashboard its plain-English per-project history. Also bump that project's stage/health/next in its one-pager and in the memory snapshot if the commit changed them.

## Dashboard-ready output (visual status)

The tracker feeds a future **My OS dashboard** that shows project status **visually / graphically**, not just as text. So keep the data render-able:
- Stable project keys; `stage` and `health` as small fixed enums (stage: idea | in-build | shipping | paused | idle | reference; health: on-track | at-risk | stalled | blocked | unknown).
- A dated progress log per project (the time series the graph plots).
- Until the real dashboard exists, emit an **interim text/ASCII status board** (project rows with stage + a health glyph, e.g. 🟢 on-track / 🟡 at-risk / 🔴 stalled/blocked / ⚪ unknown) so Arijit can see the shape at a glance. This is the stand-in the dashboard graph will replace.

## Discipline

- **Additive, then rotate.** The progress log is the learning record — appending dated entries over time is the whole point. Never delete history: when the active log grows past ~30 days, rotate older entries into a per-project archive (a `Progress log archive` section in the project's one-pager block, or a yearly file `My-Projects-archive-<year>.md`) so `My-Projects.md` stays bounded. Rotation moves; it never deletes.
- **Cross-thread.** Do not trust a single SESSION.md for the whole portfolio; reconcile against memory + vault so a clobbered SESSION.md never loses a project's status.
- **Honest health.** If a project is stalled or blocked, say so and why. Arijit wants the real picture, not green lights (see `Projects/AI-OS/Operating-Principles.md`).
- **Subagent routing.** Dispatch per the current model-economics table and Arijit's standing call: subagents inherit the session model, never a downgraded tier. Portfolio reads may still go to ONE subagent so the main loop only synthesizes and writes.

## Relationship to My OS

This tracker is the backing data for the planned **My OS** project-tracker component (a visual portfolio dashboard). Keep the memory file structured enough that a future UI can render it: stable project keys, stage enum, health enum, dated log. As Arijit adds My OS specs, capture them in `Projects/AI-OS/` and link them here.
