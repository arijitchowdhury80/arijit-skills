---
name: feature-builder
description: "Use when the user wants to build a complete feature requiring BOTH a backend service/API AND a frontend UI — 'build a [feature] with an API and a [page/form/UI]', 'create a [feature] — I need the service and the frontend', 'full-stack [feature] implementation', or any request that explicitly mentions both backend logic and frontend together. The task cannot be completed by touching only one layer. Do NOT use for backend-only work — use module-builder. Do NOT use for frontend-only work where the API already exists — use frontend-builder."
user-invocable: true
---

# Build Feature Workflow (Full Stack)

You are building a full-stack feature: **$ARGUMENTS**

This is the complete cognitive stack in one workflow. It combines thinking, backend module building, and frontend page building with all standards checkpoints inline. Use TodoWrite to track progress across all phases.

## Setup

1. Create workspace: `docs/workspace/{feature-name}/`
2. Create `_status.md`
3. Create full TodoWrite checklist (all phases below)
4. Each step writes its output to a numbered file

---

## PHASE 1: THINKING (Decide what to build)

### Step 1: Strategy Check
Write to: `01-strategy.md`

1. Does this fit the product vision?
2. Who is the target segment? (By problem/JTBD)
3. What's the trade-off? (What we're NOT building)
4. What's the key metric? (One measurable outcome)
5. What's the defensibility?

### Step 2: Value Proposition
Write to: `02-value-prop.md`

6-part JTBD: Who, Why (problem), What Before, How (solution), What After, Alternatives.

Synthesize into a 1-2 sentence value prop statement using this template:

**"For [WHO] who [WHY/PROBLEM], [PRODUCT] is a [CATEGORY] that [HOW/KEY BENEFIT]. Unlike [ALTERNATIVES], we [DIFFERENTIATOR]."**

Also draft a shorter tagline version (under 10 words) for positioning and marketing use.

### Step 3: Assumptions
Write to: `03-assumptions.md`

Identify across these categories (skip any that don't apply):
- **Value**: Will this create value for customers? Will they use it? Will they keep using it?
- **Usability**: Will people figure out how to use it? Can we onboard them fast enough?
- **Viability**: Can we monetize it? Is the cost to build justified? Will it be compliant?
- **Feasibility**: Can we build it with current tech/team? Can it perform at scale?
- **Ethics**: Should we build this at all? Privacy, bias, or fairness concerns?
- **Go-to-Market**: Can we reach the target users? Right channels, right timing, right messaging?
- **Strategy & Objectives**: Are we solving the right problem? Does this align with product vision? Can competitors copy it easily?
- **Integration**: Will this compose with existing modules cleanly?
- **Team**: Do we have the right skills and capacity? Single points of failure?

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
Write to: `04-prd.md`

8 sections:
1. **Summary**: 2-3 sentences. What and why.
2. **Background**: Context, why now, what changed.
3. **Objective**: Goal + 2-4 measurable key results (SMART OKR format).
4. **Market Segments**: For whom are we building this? Markets are defined by problems/jobs, not demographics. What constraints exist in this segment?
5. **Solution**: Key features with acceptance criteria, API contracts, technical approach, dependencies.
6. **Assumptions**: Pull from Step 3, add any new ones. Rate confidence.
7. **Release Plan**: What's in v1 vs. later. Smallest shippable increment.
8. **Open Questions**: What needs answers before or during implementation.

### Step 5: Pre-Mortem
Write to: `05-pre-mortem.md`

Tigers (real risks, classified as Launch-Blocking/Fast-Follow/Track), Paper Tigers, Elephants.
Action plans for every Launch-Blocking Tiger.

---

## PHASE 2: BACKEND (Build the module)

> **Vault protocol:** If a vault wiki was initialized for this project, invoke `record-knowledge` whenever a significant backend architectural decision is made (data store, auth strategy, API design, caching approach) — write the ADR immediately. Also invoke at Phase 2 wrap-up (Step 9) for a dev log entry.

> **Stuck protocol:** If the same implementation approach fails twice consecutively — same error, same mechanism — stop. Do not attempt a third variant. Write a failure report (what was tried, what failed, what information is needed) and surface to the user before continuing.

### Step 5.5: Load Backend Constraints
Before writing any code, read the relevant SOPs from the vault:
- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/CodingSOPs.md`
- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/TestingSOPs.md`

Extract and state explicitly:
- Which coding rules apply to this module (error handling, naming, SOLID constraints)
- Which testing rules apply (mock strategy, layer requirements, naming patterns)
- Any constraint that conflicts with the planned implementation — surface now, before code is written

Do NOT proceed to Step 6 until constraints are loaded.

### Step 6: TDD RED -- Write Failing Tests
- **For changes to existing code:** Before writing new tests, map which existing tests cover the area being modified — run `grep -r "ClassName\|function_name" tests/`. Run those tests first to confirm they pass. This is your regression baseline.

Based on PRD acceptance criteria:
- Unit tests (pure logic)
- Integration tests (real dependencies)
- Contract tests (Pydantic boundaries)

**Testing Checkpoint:**
- [ ] Tests written BEFORE implementation
- [ ] 3 test layers present
- [ ] Test names: `test_{method}_{scenario}_{expected}`
- [ ] Arrange/Act/Assert structure
- [ ] Adapter injection for mocks

### Step 7: TDD GREEN -- Write Implementation
Minimum code to pass. No gold-plating.

**Coding Checkpoint:**
- [ ] Try/except on all external calls with structured logging
- [ ] Functions max 20 lines, max 3 params, type hints
- [ ] Pydantic on every data boundary
- [ ] No bare except, no print(), no raw dicts between modules
- [ ] SOLID principles, snake_case/PascalCase naming

### Step 8: Refactor
Clean up. Tests still pass.

**Coding Checkpoint:**
- [ ] DRY, single responsibility, comments explain WHY

### Step 9: Backend Verification
```bash
ruff check . && ruff format --check . && mypy src/ --strict && pytest -v
```
All must pass.

---

## PHASE 3: FRONTEND (Build the interface)

Skip this phase if the feature has no frontend component.

> **Stuck protocol (frontend):** If the same UI approach fails twice consecutively — same test failure, same visual regression, same browser error — stop. Do not attempt a third variant. Write a failure report and surface to the user.

### Step 10: Design Thinking
Write to: `06-design-thinking.md`

Answer all 6 questions:
1. **Mental Model**: What metaphor is the user carrying?
2. **Information Architecture**: Tier assignment (Hero/Primary/Secondary/Supporting)
3. **Interaction Flow**: Happy path, 3 primary actions, error/empty/loading states
4. **Cognitive Load**: Chunk count (max 5 visible). Reduction strategy if over.
5. **Emotional Journey**: Intended feeling at each step
6. **Design Pre-Mortem**: Tigers (generic AI? mobile break? a11y fail?), Elephants

### Step 11: Choose Aesthetic
Select from: dashboard, enterprise, editorial, clean, professional.
State which and why.

### Step 11.5: Load UI/UX Constraints
Before writing any UI code, read:
- `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Standards/UIUXDesignSOP/index.md`

Extract and state explicitly for THIS interface:
- Emphasis tier rules for the tier assignments made in Step 10
- Component constraints for the selected elements
- Responsive breakpoint requirements (375px, 768px, 1024px, 1280px)
- Accessibility requirements (contrast, keyboard nav, touch targets, labels)
- Any constraint that conflicts with decisions in Steps 10–11 — surface now

Do NOT proceed to Step 12 until constraints are loaded.

### Step 12: Build UI
Use `frontend-design` skill patterns. Apply chosen aesthetic tokens.

### Step 13: UI/UX Standards Checkpoint
- [ ] Emphasis tiers assigned correctly (max 1 Hero, 2-3 Primary)
- [ ] Responsive: 375px, 768px, 1024px, 1280px
- [ ] Dark mode works (no invisible elements, no hardcoded colors)
- [ ] Accessibility: labels, keyboard nav, focus states, contrast, 44px targets
- [ ] Anti-Generic-AI: distinctive aesthetic, not default Tailwind gray

### Step 14: Browser Test
Start dev server. Test happy path, mobile, dark mode, keyboard nav, edge cases.

---

## PHASE 4: SHIP

### Step 15: Definition of Done
- [ ] All backend tests pass (ruff + mypy + pytest)
- [ ] Run `code-validator` — all items pass
- [ ] Run `test-validator` — all items pass
- [ ] Frontend works in browser (if applicable)
- [ ] Run `ui-validator` — all items pass (if frontend built)
- [ ] PRD acceptance criteria met (cross-reference Step 4)
- [ ] Launch-Blocking Tigers addressed (cross-reference Step 5)
- [ ] No open questions that block shipping

### Step 16: Update Workspace Status
- Update `_status.md` with final status
- Note deferred items (Fast-Follow Tigers, future enhancements)
- Flag workspace files for vault archival if they contain unique reasoning
- If a vault wiki exists for this project: run `record-knowledge` — dev log entry (feature complete, backend + frontend summary), any ADRs not yet written, open questions resolved during the build

---

## CONTEXT COMPACTION SURVIVAL

Every step writes to disk in `docs/workspace/{feature}/`. If context compacts:
1. Read `_status.md` -- tells you what's done, what's next
2. Read relevant numbered files for completed steps
3. Resume at next uncompleted TodoWrite item

The workspace IS the memory. The context window is temporary. The disk is permanent.
