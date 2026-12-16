---
name: module-builder
description: "Use when the user asks to build, create, or implement a backend service, module, engine, API, pipeline, processor, or any backend-only artifact — microservices, data pipelines, authentication services, rate limiters, notification engines, background job processors, and similar. Triggers on: 'build a [service/module/engine]', 'create a [backend feature]', 'implement [X] in Python/TypeScript', any standalone backend task with no UI involved. Do NOT use when the task requires both backend AND frontend — use feature-builder. Do NOT use for frontend-only work — use frontend-builder."
user-invocable: true
---

# Build Module Workflow

You are building a new backend module: **$ARGUMENTS**

This workflow runs end-to-end from thinking through implementation. Every step has its criteria embedded below. Do NOT skip steps. Use TodoWrite to create the checklist at the start and mark each item as you complete it.

## Setup

1. Create a workspace: `docs/workspace/{module-name}/`
2. Create `_status.md` in the workspace to track progress
3. Create the full TodoWrite checklist from the steps below
4. Each step writes its output to a numbered file in the workspace

---

## PHASE 1: THINKING (What to build and why)

### Step 1: Strategy Check
Write to: `docs/workspace/{module}/01-strategy.md`

Answer these 5 questions:
1. **Does this fit the product vision?** How does this module serve the overall PRISM strategy?
2. **Who is the target segment?** Define by problem/JTBD, not demographics.
3. **What's the trade-off?** What are we choosing NOT to build by building this?
4. **What's the key metric?** One measurable outcome that tells us this module succeeded.
5. **What's the defensibility?** Why can't this be trivially replicated?

If this is an internal module with no direct user, answer in terms of the system: what does this module enable that doesn't exist yet?

### Step 2: Value Proposition
Write to: `docs/workspace/{module}/02-value-prop.md`

Complete the 6-part JTBD template:
1. **Who**: Who uses this module's output? (Could be another module, a UI, or an end user)
2. **Why**: What problem does it solve? What job is it hired for?
3. **What Before**: What's the current state without this module?
4. **How**: How does the module solve it? Key capabilities.
5. **What After**: What's the improved state?
6. **Alternatives**: What else could solve this? Why is this approach better?

Synthesize into a 1-2 sentence value prop statement using this template:

**"For [WHO] who [WHY/PROBLEM], [PRODUCT] is a [CATEGORY] that [HOW/KEY BENEFIT]. Unlike [ALTERNATIVES], we [DIFFERENTIATOR]."**

Also draft a shorter tagline version (under 10 words) for positioning and marketing use.

### Step 3: Assumptions
Write to: `docs/workspace/{module}/03-assumptions.md`

Identify assumptions across these categories (skip categories that don't apply):
- **Value**: Will this module's output actually be useful?
- **Usability**: Will consumers of this module (other modules, UIs, end users) be able to use it correctly? Is the interface obvious?
- **Viability**: Is the cost (API calls, compute, complexity) justified?
- **Feasibility**: Can we build this with current tech/APIs/data?
- **Ethics**: Should we build this at all? Are there privacy, bias, or fairness concerns?
- **Go-to-Market**: If this module powers a user-facing feature, can we reach the right users? Is timing right?
- **Strategy & Objectives**: Are we solving the right problem? Does this align with the product vision? Can competitors replicate this easily?
- **Integration**: Will this compose with existing modules cleanly?
- **Team**: Do we have the skills and capacity? Are there single points of failure?

For each assumption: state it, rate confidence (high/medium/low), note what happens if wrong.

**Impact × Risk Matrix:**
Categorize each assumption into quadrants (Impact = value of validating; Risk = (1 − confidence) × recovery effort):

| | Low Risk | High Risk |
|---|---|---|
| **High Impact** | Proceed (low risk, high reward) | **Test first** (design experiment) |
| **Low Impact** | Defer (handle later) | Reject (not worth it) |

**Experiment Design for High-Impact / High-Risk assumptions:**
For each assumption in the "Test first" quadrant, design an experiment:
1. **Hypothesis**: "We believe [assumption]. If true, [outcome]. If false, [consequence]."
2. **Experiment**: Cheapest way to test this
3. **Metric**: What to measure
4. **Threshold**: What result means the assumption holds
5. **Effort**: How long this experiment takes

Prefer behavioral evidence over opinions. Prototype > survey. Usage data > focus group.

Flag the top 3 riskiest assumptions.

### Step 4: PRD
Write to: `docs/workspace/{module}/04-prd.md`

Write a focused PRD with these sections:
1. **Summary**: 2-3 sentences. What and why.
2. **Background**: Context, why now, what changed.
3. **Objective**: Goal + 2-3 measurable key results.
4. **Market Segments**: For whom are we building this? Markets are defined by problems/jobs, not demographics. What constraints exist in this segment? (For internal modules: which consuming systems or teams are the "market"?)
5. **Solution**:
   - Key features with acceptance criteria
   - Technical approach (reference existing architecture docs)
   - API contracts (input/output Pydantic models)
   - Dependencies on other modules
6. **Assumptions**: Pull from Step 3, add any new ones.
7. **Release Plan**: What's in v1 vs. later. Smallest shippable increment.
8. **Open Questions**: What needs answers before or during implementation.

### Step 5: Pre-Mortem
Write to: `docs/workspace/{module}/05-pre-mortem.md`

Assume this module ships and fails. What went wrong?

**Tigers (Real Risks)**: Problems based on evidence or clear logic.
- For each: What, Evidence, Impact
- Classify as: Launch-Blocking / Fast-Follow / Track

**Paper Tigers (Overblown Concerns)**: Sounds scary, but unlikely or manageable.
- For each: What, Why it's overblown

**Elephants (Unspoken Worries)**: Nobody's discussing this, but it could be real.
- For each: What, Investigation needed

For every Launch-Blocking Tiger: write Risk, Mitigation, Owner, Decision Date.

---

## PHASE 2: IMPLEMENTATION (TDD + Standards)

> **Vault protocol:** If a vault wiki was initialized for this project, invoke `record-knowledge` whenever a significant architectural decision is made during implementation (data store, algorithm, API design, auth strategy, tech stack choice) — write the ADR before continuing. Decisions lose context fast.

> **Stuck protocol:** If the same implementation approach fails the tests twice consecutively — same error, same mechanism — stop. Do not attempt a third variant. Write a failure report (what was tried, what failed, what information is needed) and surface to the user before continuing. Iterating on a broken approach burns compute and obscures the real problem.

### Step 5.5: Load Implementation Constraints
Before writing any code, read the relevant SOPs from the vault:
- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/CodingSOPs.md`
- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/TestingSOPs.md`

Write to: `docs/workspace/{module}/05b-sop-constraints.md`

Extract and state explicitly:
- Which coding rules apply to this module (error handling patterns, naming, SOLID constraints)
- Which testing rules apply (mock strategy, layer requirements, naming patterns)
- Any constraint that conflicts with the planned implementation — surface now, before any code is written

Do NOT proceed to Step 6 until this file is written.

### Step 6: Write Failing Tests (TDD RED)
- **For changes to existing code:** Before writing new tests, map which existing tests cover the area being modified — run `grep -r "ClassName\|function_name" tests/`. Run those tests first to confirm they pass. This is the regression baseline; any test that breaks after your changes is a regression, not a side effect.
- Write tests FIRST based on the PRD's acceptance criteria and API contracts
- Follow the 3-layer test strategy:
  - Unit tests: pure logic, no I/O
  - Integration tests: real dependencies (DB, APIs)
  - Contract tests: Pydantic model validation at boundaries

**Standards:Testing Checkpoint** -- Validate before proceeding:
- [ ] Tests written BEFORE implementation code
- [ ] All 3 test layers present (unit, integration, contract)
- [ ] Test names follow pattern: `test_{method}_{scenario}_{expected}`
- [ ] Each test has Arrange/Act/Assert structure
- [ ] Mock strategy uses adapter injection, not monkey-patching
- [ ] No testing of private methods or framework internals

### Step 7: Write Implementation (TDD GREEN)
- Write the MINIMUM code to make tests pass
- No gold-plating. No extra features. Green bar only.

**Standards:Coding Checkpoint** -- Validate before proceeding:
- [ ] Every external call wrapped in try/except with structured logging
- [ ] Logging uses structured format with context (module, operation, entity_id)
- [ ] Functions max 20 lines, max 3 parameters
- [ ] Type hints on every function signature
- [ ] Pydantic models on every data boundary
- [ ] No bare `except:`, no `print()`, no raw dicts between modules
- [ ] SOLID principles followed (single responsibility, dependency injection)
- [ ] Naming: snake_case functions/variables, PascalCase classes, UPPER_SNAKE constants

### Step 8: Refactor
- Clean up duplication, improve naming, simplify logic
- Tests must still pass after refactor

**Standards:Coding Checkpoint** -- Re-validate after refactor:
- [ ] DRY: no duplicated logic across functions
- [ ] Functions do one thing
- [ ] Comments explain WHY, not WHAT
- [ ] No dead code or commented-out blocks

### Step 9: Verification
Run the full verification suite:
```bash
ruff check . && ruff format --check . && mypy src/ --strict && pytest -v
```

**Definition of Done:**
- [ ] All tests pass
- [ ] No linting errors
- [ ] No type errors
- [ ] Run `code-validator` — all items pass
- [ ] Run `test-validator` — all items pass
- [ ] PRD acceptance criteria met (cross-reference Step 4)
- [ ] Pre-mortem launch-blockers addressed (cross-reference Step 5)

### Step 10: Update Status
- Update `docs/workspace/{module}/_status.md` with final status
- Note any deferred items (Fast-Follow Tigers, open questions)
- If workspace contains reasoning not captured in final code/docs, flag for vault archival
- If a vault wiki exists for this project: run `record-knowledge` — dev log entry (module complete, what was built, key decisions), any ADRs not yet written mid-build, open questions from Step 4 that were resolved during implementation

---

## IMPORTANT: How This Workflow Survives Context Compaction

Every step writes to disk. If context compacts mid-workflow:
1. Read `docs/workspace/{module}/_status.md`
2. Read the numbered files for completed steps
3. Resume at the next uncompleted step

The workspace IS the memory. The context window is temporary. The disk is permanent.
