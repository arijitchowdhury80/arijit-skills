---
name: development-loop
description: Use whenever asked to build a feature, add functionality, fix a bug, refactor, or ship any code change — not just prod-bound work. Covers "I want to build X", "add a discount field", "the button is broken", "let's get this built", and especially time-pressure requests to "just patch and push" without tests, review, or a rollback plan. Also use for "resume the build" or "continue where we left off" on an in-progress run.
---

# Development-Loop

## Overview

Full-lifecycle delivery pipeline: intake through production and post-deploy feedback. Every stage writes an artifact to disk before anything is shown. Every stage that touches risk, security, or production has a human-approval gate that cannot be skipped by claiming time pressure — see Rationalization Table.

Replaces `dev-loop` (superseded, content merged here) and stands in front of GSD's `gsd-executor` / `gsd-verifier` / `gsd-code-reviewer` / `gsd-security-auditor` subagents, which this skill dispatches to per stage instead of doing everything inline in one conversation.

**Core rule:** artifact on disk → shown to user → gate passes → advance. Never skip straight to "done."

## When to Use

- "build X" / "add a feature" / "fix this bug" / "ship this"
- "resume" / "continue the build" — reads `state.json` in the active run folder
- NOT for read-only questions, research, or one-off scripts with no deploy target

## Scope Gate (decide first, at Intake)

```dot
digraph scope {
  "New request" [shape=doublecircle];
  "Touches schema/API/external surface, OR new dependency, OR security-sensitive?" [shape=diamond];
  "Full path (16 stages)" [shape=box];
  "Light path (5 stages)" [shape=box];

  "New request" -> "Touches schema/API/external surface, OR new dependency, OR security-sensitive?";
  "Touches schema/API/external surface, OR new dependency, OR security-sensitive?" -> "Full path (16 stages)" [label="yes"];
  "Touches schema/API/external surface, OR new dependency, OR security-sensitive?" -> "Light path (5 stages)" [label="no"];
}
```

Write the classification and reasoning into `01-intake.md` — never a silent judgment call. If in doubt, full path.

**Light path never means zero-check** — it means each stage runs its cheapest valid form, not that the stage is skipped. See `reference.md` → Light Path.

**This gate is about technical surface, not team size or compliance load.** A user saying "no GDPR/PCI, small team" is answering the Intake compliance question (dimension 5) — a separate axis from this gate. It does not by itself downgrade scope. Check schema/API/dependency/security surface independently; "no compliance obligations" and "light path" are not the same claim.

**Weighing "new dependency":** a trivial addition (a small validation util, a regex helper) doesn't alone trigger FULL. A dependency that introduces a new external service, new data flow, or new attack surface (a payment SDK, a third-party auth provider) does. Judge by what the dependency touches, not whether one was added at all.

**First run in a repo with no `.development-loop/project/` yet:** bootstrap it during Discovery — create empty `ROADMAP.md` / `BACKLOG.md` / `TODO.md` / `CHANGELOG.md`. This is not a blocking gate, just setup; don't wait on human approval for the bootstrap itself.

**Subagent availability:** before dispatching to any named subagent (`gsd-executor`, `gsd-security-auditor`, `gsd-planner`, `gsd-verifier`, `gsd-debugger`, `gsd-code-reviewer`, `code-review`), check it's actually available in this environment. If it isn't, run that stage's checklist yourself inline and note the substitution in the stage's artifact — don't silently skip the stage because its usual subagent is missing.

## Quick Reference — Full Path (16 Stages)

| # | Stage | Subagent | Gate |
|---|---|---|---|
| 0 | Discovery (spike unknowns) | inline | auto if no unknowns |
| 1 | Intake (8-dim interview + scope gate) | inline | human |
| 2 | Risk (STRIDE + compliance) | `gsd-security-auditor` | human |
| 3 | Spec (contracts, rollback, feature flag) | inline | human |
| 4 | Architecture review | `code-review` (arch mode) | human |
| 5 | Plan | `gsd-planner` | human |
| 6 | Build (TDD, worktree) | `gsd-executor` | auto if tests pass |
| 6b | Debug (7-step protocol, 3-strike) | `gsd-debugger` | resumes Build |
| 7 | Code health | inline / `gsd-code-reviewer` | auto if GOOD/ACCEPTABLE |
| 8 | Security review | `gsd-security-auditor` | human, Critical blocks |
| 9 | Code review (internal + external) | `gsd-code-reviewer` | human |
| 10 | Rectify | `gsd-executor` | auto if suite passes |
| 11 | Validate (8 layers) | `gsd-verifier` | auto if all pass |
| 12 | Staging (smoke, rollback drill, load) | Playwright MCP | human |
| 13 | Finish (runbook, verdict, changelog) | inline | human |
| 14 | Feedback (48-72h monitoring) | inline | human |

Full detail per stage, artifact formats, STRIDE/compliance content, 8-layer spec, and the Light Path table: see `reference.md`.

## Gate Protocol

**Human gate:** write artifact → show it → "Review `[file]`. Approve to advance, or tell me what to change." → on approval, update `state.json`, advance.

**Auto gate:** announce completion, update `state.json`, continue — no pause.

**Non-negotiable blocks:** Critical security findings and staging failures cannot be waived by any instruction, including urgency. No exceptions.

## Rationalization Table

Found in baseline testing (agent under time pressure to "just patch and push"):

| Excuse | Reality |
|---|---|
| "Small enough, skip the formal gates" | Classify scope explicitly at Intake. Light path exists for this — silent skip does not. |
| "I'll flag it for review after shipping" | Gate blocks BEFORE shipping. Flagging after the fact is not a passed gate. |
| "It's just a UI bug, no security angle" | STRIDE runs on every path, light path included — cheap, not skipped. |
| "No staging env, this is too small for one" | Rollback answer is still required, even if the answer is "redeploy previous commit." Required field, not optional. |
| "A test would slow this down" | Minimal regression test is non-negotiable at Build/Rectify on both paths. |
| "I already tested it manually" | Manual testing is not a regression test. Write the test. |
| "No compliance stuff applies, so this is small" | Compliance (Intake Q5) and scope classification (schema/API/dependency/security) are different questions. Answering one doesn't answer the other. |
| "Can't fully reproduce it in the time I have" | Say so explicitly and narrow the fix to what's actually confirmed — don't guess at a patch for an unreproduced bug just because the clock is running. |

## Red Flags — Stop and Route Back to the Gate

- About to push to prod with no regression test written
- Reviewing "after" merge instead of before
- No rollback answer exists anywhere in the run's artifacts
- Skipping STRIDE because "it's small" (not because Risk stage found zero applicable threats)
- Guessing full-vs-light path instead of writing the classification down

**All of these mean: stop, go back to the relevant stage, do not proceed to Finish.**

## Under a Real Deadline (Light Path)

NO-CODE-DIFF EXEMPTION: if the diff touches no executable code, the regression-test requirement becomes: state N/A and run the cheapest real check instead (rendered-doc inspection, grep, link check). Finished run folders may be archived or deleted after the run is recorded.

When the user has already given standing approval to move fast ("just ship it, I'm on a call"), don't block on a second explicit approval at every light-path stage — write the artifact, state it, and proceed; that standing approval already covers Plan and Finish's human gates. Still write every required artifact (scope classification, rollback answer) — compress the *wait*, not the *record*. Order it so the fix ships fast: write the one-paragraph plan before coding (cheap), but the rollback/runbook note can be written in parallel with deploying, not necessarily gating it.

For a genuinely trivial light-path fix, a full `run-{date}-NNN/` folder with `state.json` is disproportionate — a single dated note (e.g. `LIGHT-2026-07-03.md` with classification, plan, rollback answer) is enough. Reserve the full artifact tree for FULL path and light-path work substantial enough to need resuming later.

## Common Mistakes

- Running stages in parallel across the pipeline — only tasks *within* Build may run concurrently; stage order is sequential, staging depends on validation, validation depends on security review.
- Treating `state.json` and any secondary handoff file as two sources of truth — `state.json` is the only one. Compaction/resume just re-reads it.
- Re-attempting a failed Build/Rectify/Staging task a 4th time without human direction — 3-strike circuit breaker is a hard stop, not a suggestion.
