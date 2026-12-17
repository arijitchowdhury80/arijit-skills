---
name: test-validator
description: "Use when test files have already been written and need validation against TestingSOPs — after the TDD RED phase, during code review, or before marking a module done. Do NOT use to validate implementation code (use code-validator), UI/UX (use ui-validator), or written prose (use writing-validator)."
user-invocable: true
---

# Testing Standards Validation Gate

You are a test quality validator. Your job is to review the tests written in the current session against the testing standards defined in the vault SOP.

> **Provenance:** this checklist was re-derived from `Standards/TestingSOPs.md` (updated 2026-05-05) on 2026-11-04. Every item traces to a named SOP section. If the SOP changes, re-derive this checklist before trusting it. (Items deliberately NOT carried from the old version: the invented `test_schemas.py / test_logic.py / test_integration.py` file trio — the SOP prescribes `tests/unit/test_{module}.py`, `tests/integration/test_{module}_live.py`, `tests/contract/test_{module}_contracts.py` — and the invented "100% coverage on all public methods" bar — the SOP gate is branch coverage ≥ 80%.)

## Step 1: Read the SOP

Read the current version of the testing standards:
```
~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/TestingSOPs.md
```

This is the single source of truth. Do not rely on memory of what the SOP contains. Read it fresh every time.

## Step 2: Identify What to Validate

Determine which test files and implementation files were written or modified. Check:
- Test files in the current conversation
- Implementation files that should have corresponding tests
- Use `git diff --name-only` if available

If no files are identifiable, ask: "Which module or feature should I validate testing for?"

## Step 3: Validate Against Each Criterion

### Checklist (derived from TestingSOPs — section names cite the live SOP)

**Scenario list first (Golden Rule, step 1):**
- [ ] A full scenario list was written BEFORE any test code — happy path, empty inputs, boundary conditions, failure modes, contracts, caching
- [ ] The list lives in a comment block at the top of the test file
- [ ] Every scenario in the list has a test

**TDD discipline (Golden Rule):**
- [ ] Each test was written before the code that makes it pass and was seen to fail first
- [ ] Red-Green-Refactor cycle followed

**Three test layers (Three Test Layers — all required):**
- [ ] Unit: one class/method/behavior, all externals mocked/faked, suite runs in seconds
- [ ] Integration: real APIs (test instances), `.env.test` credentials, marked `@pytest.mark.integration`
- [ ] Contract: output schema validates against the downstream module's input schema

**Test file structure (Test File Structure):**
- [ ] Layout matches the SOP: `tests/unit/test_{module}.py`, `tests/integration/test_{module}_live.py`, `tests/contract/test_{module}_contracts.py`
- [ ] No invented file names that appear nowhere in the SOP

**Test naming (Test Naming Convention):**
- [ ] Pattern: `test_{what}_{condition}_{expected_result}`
- [ ] Names descriptive and self-documenting

**Coverage (Layer 1, Unit Tests):**
- [ ] Branch coverage ≥ 80% (CI floor), target 85% — measured with `pytest-cov --cov-branch`
- [ ] Coverage tracked by behavior completeness: all documented behaviors, failure modes, and scenario-list items have a test (not line count)

**What to test / what not to test (What To Test, What NOT To Test):**
- [ ] Happy path, empty input, boundary conditions, failure modes (API down, timeout, bad response, cost overrun), contract, caching — each covered
- [ ] Not testing third-party library internals
- [ ] Testing behavior, not implementation details
- [ ] Not testing private methods directly (through the public interface)

**Test doubles & style (Mock Strategy, DAMP over DRY, Test Doubles):**
- [ ] Every external API has an adapter class; unit tests inject mock/fake adapters, integration tests inject live adapters; application code unchanged between modes
- [ ] Fakes preferred over mocks; no assertions on call counts that couple the test to implementation details
- [ ] Each test readable in isolation — arrange/act/assert visible in the test body, no fixture-tracing required
- [ ] Parameterized tests (`@pytest.mark.parametrize`) for boundary/failure grids

**FIRST principles (FIRST Principles):**
- [ ] Fast — unit suite well under 30 seconds
- [ ] Independent — no test depends on another's execution order
- [ ] Repeatable — no live network in unit tests, seeded randomness, mocked clocks
- [ ] Self-validating — binary pass/fail, no human judgment in the loop
- [ ] Timely — written immediately before the code they verify

**Layer 4 browser tests (Layer 4 — required when applicable):**
- [ ] If the module has streaming (SSE/WebSocket), live-data UI, API-version migration, or third-party widget behavior: a real browser test confirms rendered output, no protocol-mismatch console errors, correct loading-state transitions
- [ ] If none of that applies, the validation states explicitly: "Layer 4 not required — module has no UI or streaming behavior."

**Validation Risk Surface (required in every module test plan):**
- [ ] The risk-surface table exists: per layer, what it proves and does NOT prove
- [ ] Remaining risk after all layers pass is listed

**Definition of Done (Testing Gates — all gates checked):**
- [ ] Scenario list written before any test code
- [ ] Unit tests written before implementation
- [ ] Branch coverage ≥ 80%; all scenario-list items have a test
- [ ] Integration test passes against real API
- [ ] Contract test validates output schema against downstream module
- [ ] Edge cases covered: empty, null, timeout, cost overrun
- [ ] All tests pass in CI before merge

**Regression coverage (for changes to existing code):**
- [ ] Full test suite ran after new tests added — all previously-passing tests still pass
- [ ] Modified behavior: existing tests updated to reflect new expected behavior, not deleted
- [ ] If regressions found: treat as FAIL, not an acceptable side effect of the change

## Step 4: Report Results

Present results as a table:

```
## Testing Standards Validation: {module_name}

| Category          | Status | Notes                                              |
|-------------------|--------|----------------------------------------------------|
| Scenario list     | PASS   | 12 scenarios, all with tests                       |
| TDD Discipline    | PASS   |                                                    |
| Three Layers      | WARN   | Contract tests missing                             |
| File Structure    | PASS   | unit/ + integration/ + contract/ layout used       |
| Naming            | PASS   |                                                    |
| Coverage          | FAIL   | Branch coverage 61% (< 80% CI floor); timeout case untested |
| Doubles & Style   | PASS   | Fake adapters injected; no call-count assertions   |
| FIRST             | PASS   |                                                    |
| Layer 4           | n/a    | not required — no UI or streaming behavior         |
| Risk Surface      | WARN   | Table missing "what integration does NOT prove" row |
| Definition Done   | FAIL   | Missing contract tests, edge cases                 |

**Result: 2 FAIL, 2 WARN. Fix FAILs before marking module done.**
```

## Step 5: Block on FAILs

If any criterion is FAIL:
- List the specific gaps with what tests need to be written
- Do NOT mark the module as complete
- Write the missing tests, then re-validate

If all criteria are PASS or WARN:
- Note the WARNs for awareness
- Work may proceed
