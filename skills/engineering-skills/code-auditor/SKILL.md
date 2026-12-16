---
name: code-auditor
description: Use to audit code health, quality, structure, versioning, and best-practice compliance across one or every active codebase — detecting drift from the housekeeping SOP and reporting findings back to the project tracker. Runs periodically (via /loop or a Hermes schedule) or on demand. Invoke when the user says "audit my code", "run the auditor", "check code health", "is my code drifting", "sanitize the repos", or as the scheduled checks-and-balances arm of MyOS. Reads the project tracker to know which repos to audit.
user-invocable: true
---

# code-auditor

The enforcement arm of MyOS. The Code-Housekeeping-SOP is the *process*; this skill is what actually *checks* that every codebase follows it and catches drift before it rots. It reads the project tracker to know what exists, audits each repo, and reports health + drift back up the hierarchy (→ project tracker → Athena → Arijit).

**Standard being enforced:** vault `Standards/Code-Housekeeping-SOP.md`. Read it first — the audit checks map 1:1 to its rules.

## When it runs
- **Periodically** across every active repo (the checks-and-balances loop). Schedule via `/loop` or a Hermes cron. Do NOT auto-schedule without Arijit's OK (standing automation).
- **On demand** for one repo or all.

## Inputs (know what to audit)
1. **Project tracker** — vault `Projects/AI-OS/My-Projects.md` — for the list of active projects, their disk folders, repos, and which tool owns each. Audit the ACTIVE ones (skip parked/idle unless asked).
2. The **Code-Housekeeping-SOP** — the rule set.
3. Each repo on disk.

## Safety (obey the SOP's own parallel-work rule)
Do NOT edit or commit inside a repo that another tool/agent may be actively working (the tracker says which tool owns it). The auditor is **read-only by default** — it REPORTS, it does not fix. Only apply fixes when Arijit explicitly says "fix", and then in clean atomic commits, no push, and note he should pull.

## Per-repo audit checklist (map to the SOP)
For each repo, check and score:

1. **Structure** — frontend/backend cleanly separated? folder name = repo name? actually a git repo (not loose files)?
2. **Git hygiene** — uncommitted files? dead/stale branches (branch sprawl)? is `main` the trunk? unpushed work?
3. **Agent instructions** — AGENTS.md present + canonical, CLAUDE.md a symlink to it? Is it stale (describes an old stack)?
4. **Code health** — run what the repo has, capture pass/fail:
   - linter/formatter (`ruff check` / `eslint` / `prettier --check`)
   - type-check (`pyright` / `mypy` / `tsc --noEmit`)
   - tests (`pytest` / `deno test` / `npm test`) — note count + pass/fail
   - Show real command output; never claim "passes" without it (verification-before-completion).
5. **Versioning** — semver tags? a CHANGELOG? conventional-commit messages?
6. **Dependencies** — lockfile committed? obvious drift / unpinned prod deps?
7. **Secrets** — any `.env` / keys / credentials tracked in git? (grep the tree + `git ls-files`.)
8. **Modularization / drift** — obvious structural smells: dead code, a dead sub-app (e.g. an abandoned frontend in a backend repo), duplicated concerns, files far larger than siblings.

## Output — a drift report per repo + tracker update
For each repo produce a compact report:
```
## <repo> — audit <date>
Health: 🟢 on-track | 🟡 at-risk | 🔴 drifting
- [PASS/FAIL] <check> — <evidence / command output snippet>
Drift found:
- <the specific deviation from the SOP> → <the fix>
```
Then **report back to the project tracker**: update that project's `health` (and a one-line note) in `Projects/AI-OS/My-Projects.md` + memory `project-tracker-status.md`, and append a progress-log line: `- <date>: <project> — audit: <health>, <top drift> (code-auditor)`. This is the loop closing: findings flow up to Athena/Arijit.

## Model economics
Per-repo audits are bulk mechanical work → dispatch worker subagents at **T1 (haiku)** for the deterministic checks (run commands, grep, git state) and **T2 (sonnet)** for the judgment calls (modularization/drift assessment). Orchestration/synthesis stays at the session model. A loop that audits every repo at T3 is a cost bug.

## Discipline
- **Read-only unless told to fix.** Report drift; don't silently rewrite someone's repo.
- **Evidence, not vibes.** Every PASS/FAIL carries the command output. No naked "looks fine."
- **Close the loop.** An audit that doesn't update the tracker is half-done — the whole point is that Athena/Arijit see health without reading every repo.
- **Cheap by default.** Route workers down per the model table.

Related: `Standards/Code-Housekeeping-SOP.md`, `project-tracker` skill, `record-knowledge`, vault `Projects/ArijitOS/My-OS-Specs.md` (component 8).
