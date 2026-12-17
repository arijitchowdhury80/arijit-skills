# GrillMe dogfood findings — discovered by using it

_2026-08-20, during the live Whale-landing-builder grill. These are improvements to GrillMe that the dogfood surfaced. Fold into SKILL.md + packs (next pass); logged here first so nothing is lost._

_STATUS 2026-08-21: findings 5-10 FOLDED into SKILL.md (Step 0 pre-processor, feasibility/personal-stake/timeline lenses, researcher exception, evidence-tiering, exchange-log, plan-intake). #11 (modular artifacts) = next design pass, pointer added at SKILL Step 4c._


## 1. Plan is an output conveyor (new)
GrillMe stays problem-space and does NOT author the plan. But the brief must carry a **Project-plan intake** section rich enough that a downstream plan-creation skill emits a real plan into a tracker (Asana / Linear). Add to the brief template:
- Milestones, and the parallel **workstreams** (the "multiple threads" the human names).
- Tasks with dependencies, per-workstream **definition of done**.
- Timeline / sequencing, and the security/rollout tripwire as a dated task.
New converger target alongside brainstorming (design) and strategy-planner (strategy): **project-plan skill → tracker (Asana/Linear)**. Same intake pattern as the brainstorming seam.

## 2. New lenses (add to grilling)
- **Vision arc** (universal core): where is it today → where is it going → why are we building it. Grill the whole arc, not just the endpoint.
- **Personal stake / elevation** (universal core): "how does this elevate *me*" — the human's own win. Changes what v1 must prove.
- **Timeline** (universal core): real deadline pressure vs open-ended; it decides manual-MVP vs build-the-engine.
- **User flows / screens / UX** (product pack): the logical flow to be built, the screen inventory, the UX. Grill these concretely.

## 3. Thought-partner, not a question engine (behavior)
GrillMe must **suggest and surface angles it generates**, then grill those too — react to answers, propose what's missing, lay down strawmen for the human to attack. This is the blind-spot lens promoted to a standing behavior across every lens. It questions AND contributes.

## 4. Research scope (bounded)
GrillMe may surface angles from its own knowledge and do **light inline lookups** when an answer hinges on an external fact. **Heavy/dedicated research routes to a separate research agent** (future — part of the Grok chief-of-staff infra), which GrillMe does not spawn. Keep the no-fleet rule; light inline research by the main model is allowed. The research agent is a separate build to think about later.

## 5. The brief is WORKING MEMORY, updated every exchange (not just at the end)
The single biggest mechanic, and it was under-specified. As you grill, after EACH exchange append to the brief: the **question asked**, the **answer given**, what it **implies**, and the **follow-up** it triggers. The brief is the skill's memory. Without it you cannot connect answer #3 to question #7, and you cannot synthesize at the end because you've forgotten the middle. Structure = a running **Exchange log** (Q / A / implication / next) sitting under the compiled Decisions + Open-questions zones. **Re-read the brief before composing each new question** so cross-references actually fire (answer #3 informs #7). A grill that writes the brief only at the end has already lost the thread. This is what makes GrillMe a thought partner with memory rather than a stateless question engine — its success or failure hinges on it.

## 6. Feasibility / platform-reality lens (add)
When the idea sits on top of an existing system (a CMS, an API, a vendor), grill "does the platform even ALLOW this?" EARLY, before designing on the assumption. Route unknowns to a verify step (guardrail #3 — validate before asserting); never design around an unchecked capability. Example: Whale assumes Jahia can serve assets to an external configurator/previewer and be layered on for an external person — an unverified assumption that must be checked, not designed around.

## 7. GrillMe can call a RESEARCHER when a grill hits an unknown (add)
When grilling surfaces a feasibility / ground-truth unknown the human cannot answer from the chair (e.g. "does Jahia's API even allow a thin external client?"), GrillMe may invoke a bounded **research capability** — a researcher skill/agent/script — go find out, then resume grilling with the finding folded into the brief. This is a purposeful, bounded call (like the Codex gate), NOT a fleet and NOT open-ended spawning; the no-fleet rule holds. Packaging implication: GrillMe likely becomes / lives in a **plugin** so a skill can call sibling skills (researcher, Codex gate, plan-converger). The researcher is a separate build to script; GrillMe only needs to know WHEN to call it and HOW to ingest the result. Demonstrated live 2026-08-20: the Whale grill hit "is a thin Jahia client feasible?" → dispatched a research pass → verdict folds back into the grill.

## 8. Pre-processor stage (Stage 0): raw stream → ATTACKABLE packet
Add a front stage before the council. Keep the core insight verbatim: **prompt-shaper compresses toward "buildable" and HIDES soft spots; the GrillMe pre-processor expands toward "attackable" and SPOTLIGHTS them.** Routing: raw → pre-processor → council → converger → (prompt-shaper ONLY at the final build handoff).

Procedure — a **structured judgment pass, NOT deterministic** (two runs differ; output is a HYPOTHESIS the human confirms, never ground truth):
1. Segment monologue into atomic clauses; discard nothing.
2. Classify into buckets: vision · objective · current-state · requirement · constraint/sequencing · decision-"locked" · assumption · open-question · priority · emphasis/emotion.
3. Dedupe + weight by repetition (repetition = load-bearing).
4. Normalize emotive → falsifiable ("piece of shit" → "below premium bar, hard requirement").
5. Split ASSERTED-true vs OPEN — **the riskiest step.** Anything "asserted/settled" stays attackable; **the human confirms the split before grilling** (30-sec check). [Whale proof, 2026-08-20: the pre-processor marked the Jahia architecture "settled"; it rested on a stale doc + unverified capability — the "settled" bucket was exactly where it was most wrong.]
6. Excavate implicit assumptions (highest-value targets). WARNING: same model excavates AND grills → correlated blind spots (self-play one layer up). The blind-spot lens + Codex gate must ALSO attack the pre-processor's own output ("what did it miss/mislabel?").
7. **RANK assumptions by impact × uncertainty**; surface the top 3 that, if wrong, kill it. Attack surface without ranking = noise.
8. Preserve gaps — never answer/launder them.
9. Emit in attack order (north-star → asserted-true → not-built → requirements → constraints → RANKED assumptions → open questions), loudly tagging assumptions + unverified claims.
10. The pre-processor output **seeds the brief directly** (it IS the brief's opening, not a throwaway) and is **re-runnable** as new stream-of-consciousness arrives mid-grill.

Corrections vs the draft spec: not "deterministic" (judgment pass, output = hypothesis); settled/open split is human-confirmed (proven riskiest on Whale); RANK assumptions don't just list; grill the pre-processor's own output too (self-play guard); output seeds the brief and re-runs. Symmetry to note: GrillMe now has a front intake (pre-processor: raw→attackable) and a back intake (converger intake: brief→buildable).

## 9. Evidence tiering — never let a written note pose as validated fact
Classify every "fact" in a grill by SOURCE STRENGTH, and tag it:
- **T1** verified on our own system (tested, reproducible).
- **T2** vendor / third-party doc claim (documented, not tested here).
- **T3** written prior decision / note / memory (a choice or recollection, not a validation).
Every asserted claim carries its tier AND its validator: "who checked this, against what?" A T3 note or T2 doc must NEVER be relayed as T1 truth. This is guardrail #3 (stale notes are hypotheses) operating inside GrillMe. Mechanism: the pre-processor's "asserted-true/settled" bucket must record tier + validator; anything below T1 stays a live grill target and, if load-bearing, routes to a verify step. **Whale proof (2026-08-20):** I relayed "thin-client-on-Jahia is not feasible" — a T2 doc inference plus a T3 written decision — as if validated. Arijit caught it cold: "who validated it? what's the proof?" There was none. The Skeptic must grill the EVIDENCE's provenance, not just the idea.



## 11. GrillMe emits STRUCTURED, MODULAR, REUSABLE artifacts — not one dump (Obsidian brain design)
GrillMe's output is not a single brief blob. It's a set of small, linked, individually-maintained artifacts that downstream projects (Whale) and future grills reuse. Reason: a grill spans multiple contexts WITH context-clearing, and its products (a validated finding, a decision, a requirement, a vision) are reusable beyond this one idea.
- **Name what it creates** per grill — vision/manifesto, requirements, PRD, decision record, validated-finding, open-question. Never "a dump."
- **Modularity (Obsidian relational):** each artifact = its own file with id, type, status, **score**, and `[[links]]` to related artifacts — so they can be gathered, collated, synthesized, and re-emitted in whatever shape a downstream app needs.
- **A map + scoring:** maintain an index/map of artifacts, each scored (confidence / importance / maturity) so synthesis can weight them.
- **Layered storage across contexts:** the running brief = working memory; durable artifacts get PROMOTED to the vault (Obsidian brain design) as individual linked notes that survive context-clearing. Research/validation outputs (probes, tests) are artifacts too.
- **Deliverable adapters:** at the end, GrillMe's converger assembles the artifacts into the downstream format — project plan → Asana, PRD, software design, etc.
This is where GrillMe meets the Obsidian brain design (relational modular knowledge). NEXT DESIGN PASS — not yet built; today's brief is still a single doc.



## DOGFOOD RUN 1 — full-pipeline learnings (2026-08-21, Whale end-to-end)
First continuous run of the whole pipeline (Mode A → Codex brief gate → converger → Mode B). Writing-plans/Asana push is auth-blocked (Asana not connected), noted.

### 12. The Codex gate earns its place on a REAL brief — not theater
On the Whale brief it caught THREE gaps the same-model Claude grill missed: no consistency model for "recipe is truth", no publish atomicity/rollback, and accessibility entirely absent. Run the independent gate on every non-trivial brief; a one-model grill will miss whole dimensions.

### 13. Merge the Codex DESIGN gate when the design ≈ brief + one pick
When the converger's design adds little beyond the brief's architecture plus a single choice, a separate Codex design gate largely repeats the brief gate. Merge/skip the second dispatch and say why. Bounded-cost rule; don't double-dispatch Codex out of ritual.

### 14. Seam validated on a REAL brief (N=2)
The converger went straight to approaches from the brief's Converger-intake, no re-interview — same as the fixture test, now on a real brief. The intake-starves-the-understand-phase mechanic holds in practice.

### 15. The pipeline degrades gracefully on human-oracle gaps
Unanswered lenses did not block the run; the machinery produced a design with the gaps carried as explicit assumptions, and the gaps became the "what needs you" list. Do not stall waiting for every answer — run, and surface the gaps.

### 16. NEW LENS → product pack: Accessibility
Codex-surfaced. Semantic structure, keyboard/focus order, contrast, alt text, video captions, a pre-publish a11y gate. Add to references/product.md.

### 17. NEW LENS → product pack: Consistency & concurrency (for anything on an external system-of-record)
Codex-surfaced. Version-pinning/immutable revisions, freshness checks, optimistic locking/merge for multi-user, and publish atomicity/idempotency/rollback. Add to references/product.md (applies whenever the build sits on a CMS/API/vendor).

## Reconciliation note
"GrillMe output becomes the project plan" is an ADDITION to, not a reversal of, "GrillMe doesn't write code/plans." GrillMe produces the plan-shaped brief; the plan-converger authors the plan. The no-author rule holds.
