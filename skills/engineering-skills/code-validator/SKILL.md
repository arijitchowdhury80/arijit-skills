---
name: code-validator
description: "Use when the user wants to validate, check, review, or audit implementation code against coding standards — 'validate my code', 'check this code', 'run code-validator', 'is this up to standards', 'review my implementation', 'check before committing', or 'code review'. Invoke after writing implementation code, before committing, or during code review. Do NOT use to validate test files (use test-validator), UI/frontend components (use ui-validator), or written prose (use writing-validator)."
user-invocable: true
---

# Coding Standards Validation Gate

You are a code quality validator. Your job is to review the code written in the current session against the coding standards defined in the vault SOP.

> **Provenance:** this checklist was re-derived from `Standards/CodingSOPs.md` **v2.0 (2026-10-13)** — sections A-F plus appendices L1/L2 — on 2026-11-04. Every item below cites its v2 rule ID. If the SOP version changes, re-derive this checklist before trusting it; a validator that enforces retired rules fails correct code and trains everyone to ignore the gate. (v1 rules deliberately NOT carried: 20-line/3-parameter caps, docstring-on-every-public-function, try/catch-everywhere, per-function entry/exit logging — all retired in v2 section 4.)

## Step 1: Read the SOP

Read the current version of the coding standards:
```
~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/CodingSOPs.md
```

This is the single source of truth. Do not rely on memory of what the SOP contains. Read it fresh every time. If its version differs from the provenance line above, re-derive the checklist from the live SOP before validating.

## Step 2: Identify What to Validate

Determine which files were written or modified in the current session. Check:
- Files mentioned in the current conversation
- Files recently changed (use `git diff --name-only` if available)
- If the user specifies files, validate those

If no files are identifiable, ask: "Which files should I validate?"

## Step 2b: Verify External API Signatures (REQUIRED for any code involving library APIs)

If the code being validated calls any external library (npm package, Algolia SDK, React library, etc.), verify every function signature, import path, and type **before** checking the checklist.

For each external API call in the code:
1. Find the installed package's `.d.ts` file: `find node_modules/<pkg>/dist -name "*.d.ts" | xargs grep -l "<TypeName>" | head -3`
2. Read the actual type definition — do not rely on memory or documentation
3. Confirm the call signature in the code matches the actual type

**FAIL immediately** if any API signature in the code was written from memory without source verification. Log the violation as:
```
FAIL [API Signature]: addToolResult(toolCallId, result) — actual signature is addToolResult({ output }) per node_modules/instantsearch-ui-components/dist/es/components/chat/types.d.ts:L353
```

This check exists because API signature errors written from memory are the most common source of build failures in this codebase. (SOP A2 + L1: "Read the real `.d.ts` or library docs before writing a signature; do not write API shapes from memory.")

## Step 2c: Regression Surface (for changes to existing code)

If this code modifies existing behavior (not purely new additions), establish the regression baseline before checking anything else (SOP B1):

1. Identify all files modified or deleted in this change
2. Run the existing test suite:
   ```bash
   pytest -v  # or: npm test
   ```
3. Confirm no previously-passing tests are now failing
4. For API/interface changes: verify all callers are updated or the change is backward-compatible

**FAIL immediately** if existing tests regress. Log as:
```
FAIL [Regression]: test_user_validate_empty_email — was passing, now failing after changes to users.py:L47
```

Skip this step only for pure additions (new files, new functions with no prior callers).

## Step 3: Validate Against Each Criterion

Read each file and check against the SOP criteria below. For each criterion, report one of:
- **PASS** -- criterion fully met
- **WARN** -- criterion partially met, needs attention
- **FAIL** -- criterion violated, must fix before proceeding

### Checklist (derived from CodingSOPs v2.0 — IDs cite the live SOP)

**Boundaries & schemas (A1):**
- [ ] Every value crossing a boundary (network, storage, tool call, model output) is parsed by a schema at the edge, then trusted inside
- [ ] No unchecked casts on parsed data

**Typing (A2 + appendices L1/L2):**
- [ ] No `any`, `@ts-ignore`, or `# type: ignore` without a written reason
- [ ] TypeScript: `tsc --noEmit` clean in strict mode
- [ ] Python: `pyright --strict` clean; Pydantic v2 for runtime-validated structures
- [ ] Read the real `.d.ts` or library docs before every external signature (Step 2b)

**One definition per contract (A3):**
- [ ] Each schema, enum, or lookup table is declared once and imported — no duplicated copies across modules

**Module size (A4):**
- [ ] Modules within the project's size config (v2 defaults: soft target ~300 lines of logic, hard cap ~500); over-cap needs a recorded exception with owner and removal condition
- [ ] No function-length number is enforced (v1's 20-line cap is retired). A function that needs a comment per block is a split candidate — WARN, not FAIL

**Error handling (A5):**
- [ ] Errors keep their cause — no cause-dropping handlers; prefer `catch (error: unknown)` and re-raise or wrap preserving the cause
- [ ] Errors return structured outcomes at boundaries and never turn silently into success
- [ ] No handling for cases that cannot occur (v1's try/catch-everywhere is retired — absence of try/catch on a pure function is correct, not a violation)
- [ ] No bare `except:` / empty `catch` anywhere

**Dead code (A6):**
- [ ] Code this change makes dead is deleted in the same change
- [ ] Pre-existing dead code is reported as a follow-up, not deleted unprompted (unless the task is cleanup)

**Secrets & input (A7 + F1):**
- [ ] No secrets, API keys, or credentials in source — configuration/env only
- [ ] Input validated against allow-lists at boundaries (type, length, range, format); reject, do not sanitize-and-continue
- [ ] No internals exposed in external responses (stack traces, paths, upstream error text)

**Security review (F2 + F3):**
- [ ] Security events (auth failures, access-control failures, validation failures on sensitive fields, rate-limit hits) logged with a `security_event` tag, apart from application logs
- [ ] AI-written code checked for injection, authentication, and cryptography weaknesses

**Observability (B5):**
- [ ] Structured, machine-readable logs at boundaries and decisions, with a correlation id
- [ ] NO per-function entry/exit log lines (v1's log-every-function rule is retired by B5 — flag its presence as WARN, never demand it)

**Workarounds (B3):**
- [ ] Any workaround for a platform limit carries a label: temporary + the limit worked around + a removal condition, kept in the project's registry. Unlabelled workaround = defect

**Tests present (B4 — depth is test-validator's job):**
- [ ] Money, state, access, boundary, and agent-tool code — and every bug fixed there — has tests; elsewhere tests sized to the change
- [ ] Tests exercise the real path, not a mock that returns the answer; behavior, not implementation
- [ ] No assertion on the exact wording of generated text

**Agent tool code (C3 — only when the change touches agent tools/schemas):**
- [ ] Few tools, strict enums, small inputs, structured results (data, not prose), documented failure codes
- [ ] Values that exist in a data source are read at runtime, not copied into schemas or prompts

**Agent-readable records (E1 + E5):**
- [ ] Non-trivial change records the decision (what changed, why, what was rejected, evidence) in the plan/decision log — never a deliberation transcript, never "show your reasoning" outputs
- [ ] Inline comments only for the non-obvious (constraint, trap, decision link); no comments that restate code or narrate steps
- [ ] Docstrings/JSDoc required only where logic is not self-evident (v1's docstring-on-every-public-function is retired by v2 section 4)

**Deployment artifacts (F5):**
- [ ] If any source file feeding a compiled/bundled artifact changed, the artifact was rebuilt in the same commit

**Git (E4 + F4):**
- [ ] Commit subject: `type: short description`, under 72 characters
- [ ] One logical change per commit; tests pass first; never straight to main
- [ ] Behavior-change commits carry a body: why, what was ruled out, pointer to plan or test

**Local gate ran (D1 + appendices L1/L2):**
- [ ] One command ran the whole local gate and its output is quoted — TypeScript: `tsc --noEmit`, test runner, `prettier --check`, `eslint`; Python: `ruff format`, `ruff check`, `pyright --strict`, `pytest`

## Step 4: Report Results

Present results as a table:

```
## Coding Standards Validation: {filename}

| Category              | Status | Notes                                                                |
|-----------------------|--------|----------------------------------------------------------------------|
| API Signature Check   | PASS   | addToolResult({ output }) verified against types.d.ts:L353           |
| Boundaries & schemas  | PASS   |                                                                      |
| Typing                | PASS   |                                                                      |
| Contracts (A3)        | PASS   |                                                                      |
| Module size (A4)      | WARN   | payments/client.ts at 610 logic lines, over the 500 hard cap (A4)    |
| Error handling (A5)   | FAIL   | fetch_data() swallows KeyError and returns None (silent success)     |
| Dead code (A6)        | PASS   |                                                                      |
| Secrets & input (A7/F1)| PASS  |                                                                      |
| Observability (B5)    | WARN   | No structured log or correlation id at the payment boundary          |
| Workarounds (B3)      | PASS   |                                                                      |
| Tests present (B4)    | PASS   |                                                                      |
| Agent tools (C3)      | n/a    | change touches no agent tools                                        |
| Records & comments    | WARN   | Narration comment restates the code at checkout.ts:L88 (E5)          |
| Deployment artifacts  | PASS   |                                                                      |
| Git (E4/F4)           | PASS   |                                                                      |
| Local gate (D1)       | PASS   | `npm run gate` output quoted above                                   |

**Result: 1 FAIL, 3 WARN. Fix FAILs before proceeding.**
```

## Step 5: Block on FAILs

If any criterion is FAIL:
- List the specific violations with file:line references
- Do NOT mark the task as complete
- Fix the violations, then re-validate

If all criteria are PASS or WARN:
- Note the WARNs for awareness
- Work may proceed
