---
name: code-review
description: Use when completing tasks, implementing major features, or before merging — covers the full review lifecycle: when to trigger, how to run the review (internal subagent or automated PR bot), and how to evaluate and act on feedback. Replaces superpowers:requesting-code-review and superpowers:receiving-code-review.
---

# Code Review

One skill, three phases: trigger → execute → receive. Code review requires technical rigor at every phase.

---

## Phase 1 — When to Trigger

**Mandatory:**
- After each task in subagent-driven development
- After completing a major feature
- Before merge to main

**Optional but valuable:**
- When stuck (fresh eyes)
- Before a refactor (establish a baseline)
- After fixing a complex bug

---

## Phase 2 — Execute the Review

Two modes depending on context. Pick one.

### Mode A — Internal Subagent (mid-session, pre-PR)

Use when: work is complete locally, no GitHub PR exists yet, or you want a review before pushing.

**Step 1: Get git SHAs**
```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or origin/main
HEAD_SHA=$(git rev-parse HEAD)
```

**Step 2: Dispatch code reviewer subagent**

Use the Agent tool (subagent_type: general-purpose). Prompt template in `code-reviewer.md`.

Placeholders:
- `{DESCRIPTION}` — what you built
- `{PLAN_OR_REQUIREMENTS}` — what it should do (plan file path, task text, or requirements)
- `{BASE_SHA}` — starting commit
- `{HEAD_SHA}` — ending commit

Reviewer returns: Strengths, Issues (Critical / Important / Minor), Recommendations, Assessment verdict.

### Mode B — PR Review (GitHub PR exists)

Use when: code is pushed, a GitHub PR is open.

There is no automated PR-review bot installed here; the review is still a reviewer subagent you dispatch. Run Mode A against the PR's merge-base diff:

```bash
BASE_SHA=$(git merge-base origin/main HEAD)
HEAD_SHA=$(git rev-parse HEAD)
```

Fold in any existing reviewer comments (`gh pr view --json reviews,comments`) and act on them in Phase 3; reply in-thread per GitHub PR Replies below.

---

## Phase 3 — Receive and Act on Feedback

**The response pattern:**
```
1. READ   — complete feedback without reacting
2. RESTATE — understand the requirement in your own words (or ask)
3. VERIFY  — check against codebase reality
4. EVALUATE — is this technically sound for THIS codebase?
5. RESPOND — technical acknowledgment or reasoned pushback
6. IMPLEMENT — one item at a time, test each
```

**Severity handling:**
- Critical: fix immediately, do not proceed
- Important: fix before the next task
- Minor: note for later

### No performative agreement. Ever.

**Never:**
- "You're absolutely right!"
- "Great point!" / "Excellent feedback!"
- "Let me implement that now" (before verification)

**Instead:** restate the technical requirement, ask if unclear, or just fix it.

When feedback IS correct, acknowledge with action:
```
✅ "Fixed. [Brief description of what changed]"
✅ "Good catch — [specific issue]. Fixed at [location]."
✅ [Just fix it and show the code]
```

No thanks. Actions speak.

### Unclear feedback

If any item is unclear, stop. Do not implement anything.

Ask for clarification on all unclear items before starting. Items may be related — partial understanding produces wrong implementation.

### When to push back

Push back when:
- The suggestion breaks existing functionality
- The reviewer lacks full context
- It violates YAGNI (grep for actual usage first)
- It's technically incorrect for this stack
- It conflicts with prior architectural decisions

How to push back: technical reasoning, not defensiveness. Reference working tests or code. Involve the user if it's architectural.

### Handling external reviewer feedback

Before implementing suggestions from external reviewers:
1. Check: is this technically correct for THIS codebase?
2. Check: does it break existing functionality?
3. Check: is there a reason the current implementation exists?
4. Check: does the reviewer understand the full context?

External feedback = suggestions to evaluate, not orders to follow.

### YAGNI check

If a reviewer suggests "implementing properly" for a feature:
```bash
grep -r "endpoint_name\|function_name" .
```
If nothing calls it: "This isn't called. Remove it (YAGNI)?"

### Graceful correction

If you pushed back and were wrong:
```
✅ "You were right — checked [X] and it does [Y]. Implementing now."
✅ "Verified — my initial read was wrong because [reason]. Fixing."
```
State it factually and move on. No apology, no over-explanation.

---

## Implementation Order (multi-item feedback)

1. Clarify anything unclear FIRST
2. Then implement:
   - Blocking issues (crashes, security, data loss)
   - Simple fixes (typos, imports, obvious corrections)
   - Complex fixes (refactoring, logic changes)
3. Test each fix individually
4. Verify no regressions

---

## GitHub PR Replies

When replying to inline review comments on GitHub, reply in the thread:
```bash
gh api repos/{owner}/{repo}/pulls/{pr}/comments/{id}/replies
```
Not as a top-level PR comment.

---

## Red Lines

- Never skip review because "it's simple"
- Never ignore Critical issues
- Never proceed with unfixed Important issues
- Never implement blindly — verify against the codebase first
- Never batch all fixes without testing each one
