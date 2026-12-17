# Development-Loop Reference

## Artifact Schema

```
.development-loop/
  project/
    ROADMAP.md
    BACKLOG.md
    PROJECT-PLAN.md
    TODO.md
    CODE-HEALTH-BASELINE.md
    CHANGELOG.md

  run-{YYYY-MM-DD-NNN}/
    state.json                 ← single source of truth. Resume reads this, nothing else.

    00-discovery.md
    01-intake.md                ← includes scope classification: FULL | LIGHT + reasoning
    02-requirements.md
    03-risk-assessment.md       ← STRIDE + compliance gap analysis
    04-spec.md                  ← contracts, rollback strategy, feature flag plan
    05-architecture-review.md
    06-plan.md
    07-build-log.md
    07b-debug-log.md            ← only if Debug triggered
    08-code-health-report.md
    09-security-review.md
    10-review-findings.md
    10b-external-review.md
    10c-best-practices.md
    11-action-plan.md
    12-rectify-log.md
    13-validate-report.md       ← 8-layer
    14-staging-report.md
    15-runbook.md
    16-verdict.md
    17-feedback-plan.md
    17b-iteration-input.md
```

### state.json

```json
{
  "mode": "FULL | LIGHT",
  "run_id": "2026-07-03-001",
  "project": "project-name",
  "feature": "feature-name",
  "status": "IN_PROGRESS | WAITING_FOR_HUMAN | BLOCKED | FINISHED | ABANDONED",
  "current_stage": "DISCOVERY | INTAKE | RISK | SPEC | ARCH_REVIEW | PLAN | BUILD | DEBUG | CODE_HEALTH | SECURITY | CODE_REVIEW | RECTIFY | VALIDATE | STAGING | FINISH | FEEDBACK",
  "builder": "module-builder | feature-builder | frontend-builder",
  "retry_counts": { "BUILD": 0, "DEBUG": 0, "RECTIFY": 0, "STAGING": 0 },
  "strike_log": [],
  "gates": {}
}
```

---

## Light Path (5 Stages)

Triggered when Intake classifies scope as LIGHT (no schema/API/external-surface change, no new dependency, not security-sensitive). Each stage below still runs — cheapest valid form, never zero.

1. **Intake** — one paragraph: what's broken, why, scope classification written down.
2. **Plan** — one paragraph: files touched, test approach. No formal `06-plan.md` template, but still written to disk.
3. **Build** — TDD still applies: minimal regression test required, not optional. Cheap STRIDE gut-check (one line: "no new attack surface, reason: X") — required field, not skipped.
4. **Validate** — Layers 1, 2, 8 only (static analysis, unit tests, SOP compliance). Layers 3–7 (integration/contract/E2E/perf/security-regression) skip only if the run genuinely has no external consumers, no DB/infra changes, and no perf-sensitive path — state which ones skip and why in `13-validate-report.md`.
5. **Finish** — rollback answer required even if trivial ("redeploy previous commit, no migration to reverse"). No staging stage, no 48h feedback stage — but the rollback field is never blank.

If any of these turn up something bigger mid-flight (touches a schema after all, opens new attack surface) — stop, reclassify to FULL, continue from the current stage forward under full-path rules.

---

## Full Path — Stage Detail

### STAGE 0 — DISCOVERY
Spike unknowns. Skip straight to Intake if domain is well-understood. Gate: auto-proceed if no unresolved unknowns; human review if unknowns remain.

### STAGE 1 — INTAKE
Eight-dimension Socratic interview, one question at a time, each conditioned on the prior answer:

1. What business problem does this solve — not the feature, the problem? Who experiences it, how often, measurable cost of not solving it?
2. Who are the users? What are they doing instead today? What constraints do they operate under?
3. What does success look like in numbers — SLAs, error rates, conversion targets, uptime?
4. What's explicitly NOT in scope for this iteration?
5. What compliance obligations apply — GDPR, SOC2, HIPAA, PCI? What do they specifically require here?
6. What systems does this touch — internal services, external APIs, data sources? Constraints on those integrations?
7. What existing architectural constraints apply — stack mandates, conventions, infra limits?
8. What don't we know yet that we'd need to discover before writing a spec?

Reflect back a 2-3 sentence synthesis, ask what was missed. Write `01-intake.md` (includes scope classification) + `02-requirements.md`. Gate: human review.

### STAGE 2 — RISK ASSESSMENT
Dispatch to `gsd-security-auditor` (or inline if unavailable). Produces:
- Pre-mortem: top failure modes (likelihood × impact × mitigation)
- STRIDE threat model per component: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege
- Compliance gap analysis per requirement (skip mapping only if zero regimes apply per Intake answer 5 — state that explicitly, don't omit silently)
- Go/No-Go recommendation

Write `03-risk-assessment.md`. Gate: human review — risk decisions are always human decisions.

### STAGE 3 — SPEC
Contract-first, no prose: API signatures, schema fields, event types. Builder selection locks here (module-builder / feature-builder / frontend-builder) — cannot change after approval.

`04-spec.md` must include:
- Builder + reasoning
- API contracts (every endpoint, request, response, error codes)
- Data models (fields, types, constraints, relationships)
- Observability spec (metrics, logs, traces)
- Rollback strategy — exact steps, required field even when trivial
- Feature flag strategy (name, default, rollout, cleanup criteria)
- Migration plan if schema changes (zero-downtime approach, backward-compat window)

Gate: human review.

### STAGE 4 — ARCHITECTURE REVIEW
Dispatch to `code-review` in architecture mode (reviews the spec document, not code): API design correctness, data model normalization, N+1 traps, observability spec covers actual failure modes from Risk, coupling/cohesion, rollback strategy actually works given the migration plan, scalability at 10x/100x, security posture vs. STRIDE findings.

Write `05-architecture-review.md`: Critical / Important / Minor + verdict. Gate: human review.

### STAGE 5 — PLAN
Dispatch to `gsd-planner`. `06-plan.md` must include: builder selected, branch strategy, test strategy matrix (test layer per requirement), migration execution order (each step: reversible? validation query?), CI/CD gate definitions, story breakdown (files, test layer, RED test, acceptance criteria, dependencies per task). Update project `TODO.md`. Gate: human review.

### STAGE 6 — BUILD
Isolated worktree → selected builder → TDD per task (RED → implement → GREEN → REFACTOR → verify no regressions). First failure routes to Debug (6b). After all tasks: full suite run, append `07-build-log.md`. Independent tasks within this stage may run concurrently via `gsd-executor` wave dispatch — stage order itself stays sequential. Gate: auto-proceed if suite passes; Debug if any failure; 3-strike escalate.

### STAGE 6b — DEBUG
Dispatch to `gsd-debugger`. Every failure in Build, Validate, Staging, or Production routes here before any retry. 7 steps, no shortcuts:

1. **Reproduce** — minimal case, confirm deterministic, document exact steps.
2. **Characterize** — Logic / Data / Integration / Configuration / Concurrency / Infrastructure / Test error.
3. **Trace** — inputs → actual vs expected output → exact divergence point. Add logging if unclear, never debug blind.
4. **Hypothesize** — one specific falsifiable hypothesis, written down before testing.
5. **Verify** — test the hypothesis against the minimal repro. Rejected → new hypothesis, repeat from 4.
6. **Fix** — targeted root-cause fix, not a workaround. Fix spans >1 logical unit → stop, surface to human (likely architectural).
7. **Regression test** — write a test that would have caught this. Non-negotiable.

`07b-debug-log.md`: failure, reproduction, category, trace, hypothesis, verification, fix applied, regression test written, root cause summary.

Strike tracking: Strike 1 — hypothesis wrong, new hypothesis. Strike 2 — reconsider category. Strike 3 — BLOCKED, diagnostic report to human, no 4th attempt without direction.

### STAGE 7 — CODE HEALTH
Complexity (cyclomatic >10, cognitive >15, function >50 lines, file >300 lines, nesting >4), duplication (>6 lines), dead code, documentation gaps, dependency health for touched package files. `08-code-health-report.md`. Gate: auto-proceed if GOOD/ACCEPTABLE; human review if NEEDS ATTENTION.

### STAGE 8 — SECURITY REVIEW
Dispatch to `gsd-security-auditor`. OWASP Top 10 pass, dependency CVE scan, secrets scan, STRIDE validation against Stage 2 findings, auth/authz boundary check, input validation completeness, error message audit (no stack traces/sensitive data leaked). `09-security-review.md`: Critical/High/Medium + STRIDE validation table. Gate: human review — Critical blocks, no exceptions, no overrides.

### STAGE 9 — CODE REVIEW
Dispatch to `gsd-code-reviewer` (internal) + `code-review` PR bot (external, if PR exists and plugin installed). Checks: spec/plan alignment, error handling completeness, test coverage vs. strategy matrix, no premature/missing abstractions, N+1/unbounded-loop/pagination red flags. `10-review-findings.md` + `10b-external-review.md`.

Best-practices synthesis → `10c-best-practices.md`: patterns that worked, anti-patterns found, test gaps identified, SOP updates triggered, lessons for next feature. Invoke `record-knowledge` for any SOP updates.

Merge Critical/Important into `11-action-plan.md`. Gate: human review.

### STAGE 10 — RECTIFY
Per approved item: implement → full suite → verify no regressions → append `12-rectify-log.md`. Gate: auto-proceed if suite passes; 3-strike → Debug.

### STAGE 11 — VALIDATE (8 Layers)
Dispatch to `gsd-verifier`.

1. **Static analysis** — type check, lint, then **invoke the `code-validator` skill** (Skill tool) against CodingSOPs. Actual invocation — not an inline read-through. It's an always-available skill; there's no "inline if unavailable" case for it.
2. **Unit tests** — all pass, coverage vs. baseline (flag any drop).
3. **Integration tests** — real DB/cache/queue, no mocks at this layer. Real sandbox for external APIs.
4. **Contract tests** — schema matches `04-spec.md` exactly. Violations are Critical.
5. **E2E (Playwright)** — critical journeys, happy path, key error paths, cross-browser if specified.
6. **Performance** — latency vs. SLA, query EXPLAIN ANALYZE, memory footprint, throughput at peak.
7. **Security regression** — rescan dependencies, confirm Stage 8 Criticals still mitigated, no new secrets.
8. **SOP compliance** — **invoke the `test-validator` skill**, and for frontend **invoke the `ui-validator` skill** (Skill tool — always-available skills; never substitute an inline checklist for them), plus `superpowers:verification-before-completion` — actual command output for every layer above.

`13-validate-report.md` per layer PASS/FAIL. Gate: auto-proceed if all 8 pass; human review if any fail.

### STAGE 12 — STAGING
Playwright MCP: smoke tests on critical journeys, observability firing per spec, rollback drill executed (not just documented), feature flag default verified, integration validation in staging config, load test at expected peak. `14-staging-report.md`. Gate: human review, mandatory — production never follows directly from Validate.

### STAGE 13 — FINISH
`15-runbook.md`: pre-deployment checklist, deployment steps, post-deploy validation (15-min window), rollback trigger + procedure, monitoring table, feature flag cleanup criteria.
`16-verdict.md`: deployment decision, timestamp, flag state, stakeholders notified, post-deploy owner, deferred findings.
Update project `CHANGELOG.md`, `ROADMAP.md`, `TODO.md`. Invoke `record-knowledge`. Gate: human review — final production decision.

### STAGE 14 — FEEDBACK LOOP
Not optional. `17-feedback-plan.md`: monitoring checks (first 48h), error rate tracking + rollback trigger, user feedback collection plan, performance tracking vs. SLA, iteration triggers (conditions that move this back to backlog).

After 48-72h: `17b-iteration-input.md` — actual metrics/errors/feedback, feeds next feature's Risk stage. Update project `BACKLOG.md`. Invoke `record-knowledge` for lessons learned. Gate: human review — feature isn't complete until this is written.

---

## Execution Rules

1. Everything on disk before being shown.
2. Stage order is sequential — only tasks within Build parallelize.
3. `state.json` always current before any user-facing output.
4. Builder selection locks at Spec approval.
5. Debug always precedes retry.
6. Full suite must pass at Build and Rectify before auto-proceed.
7. All 8 validation layers must pass before Staging.
8. Critical security findings block production, no exceptions.
9. Staging sign-off mandatory, no direct Validate → Production.
10. Rollback procedure tested in Staging (full path) or explicitly stated (light path) — never just assumed.
11. Feedback Loop not optional on full path.
12. `record-knowledge` fires at Finish and Feedback.
13. Project artifacts (ROADMAP/TODO/CHANGELOG) updated at Finish.
14. Regression test written for every Debug resolution, no exceptions.
