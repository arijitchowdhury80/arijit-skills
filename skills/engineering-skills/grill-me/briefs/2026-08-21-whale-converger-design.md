# Whale — converger output (design), from the GrillMe brief
_2026-08-21 · converger = brainstorming · input = 2026-08-20-whale-landing-builder brief (Mode A closed)_

Ran the converger against the brief's Converger-intake — did NOT re-interview; went straight to approaches. Carries the brief's surviving objections (A1/A3/A4) and human-oracle gaps as assumptions to confirm.

## The one decision v1 turns on: the render path (answers A3 — preview===publish)

**Approach A — Our-renderer.** React components mirror the 9 Jahia components; the recipe renders to a live preview using referenced Jahia asset URLs (thin layer, proven for images). Fast, already partly built (the hero slice). **Risk:** our render ≠ Jahia's published render → drift (the A3 lie).

**Approach B — Jahia-render-through.** Render the composed page via Jahia's own render endpoint (draft workspace). preview===publish by construction. **Risk:** Jahia render endpoint UNVERIFIED (probe came back empty); coupling to Jahia; read-after-write lag on the cluster.

**Approach C — Hybrid.** Our-renderer for fast live editing + a **pre-publish "true preview"** that round-trips the recipe through Jahia and shows the marketer the real published render for approval. Catches drift before it ships. More work.

**Recommendation → A + a lite pre-publish fidelity gate (evolve to C).**
Reason, graded against the brief: the MVP's job is to prove **A4 (marketers self-serve)** and the ~10-page flow — an *adoption* test, not a fidelity showcase. Our-renderer is fastest to that. A3 drift is de-risked by a pre-publish gate that renders through Jahia for a final eyeball before publish. That gate depends on the unverified Jahia render endpoint, so **it is itself a v1 spike** (verify the render endpoint early — feasibility lens).

## Short design / spec (v1)
- **Recipe** (durable truth): ordered `[{componentType, jahiaAssetRef, fields}]`. Never store rendered HTML.
- **Renderer:** React library mirroring the 9 components (7 dynamic / 2 fixed); renders recipe → live preview via referenced Jahia asset URLs (public assets need no proxy; authed via `/api/jahia/file`).
- **Pre-publish fidelity gate (spike):** before publish, render the recipe through Jahia (draft) and show the marketer the real render to approve. Verify the Jahia render endpoint exists FIRST.
- **Publish:** one batched GraphQL mutation; verify with `nodeByPath` (read-after-write lag).
- **Auth:** auth-aware from day one (a user/identity object threads through), Okta wiring sequenced later — not retrofitted.
- **Scope:** hero (done) + the other 6 dynamic components; 2 fixed. Fixed 9-slot form for v1 (extensibility = open lens 5, confirm with Arijit).

## Surviving objections — how the design answers each
- **A3 (fidelity):** pre-publish Jahia-render gate catches drift. Caveat: gate depends on the unverified render endpoint → spike it first.
- **A4 (self-serve to premium):** bound "ugly" — constrained layouts + the 5 approved hero variants; measure adoption over the 10 pages, don't assume it.
- **A1 (6-weeks-removable):** instrument time-per-page in the MVP and compare to the 6-week baseline → the ROI claim becomes measured, not asserted.

## Assumptions to confirm with Arijit (human-oracle gaps carried from the grill)
Definition-of-done (pixel-faithful vs representative), where the 6 weeks actually go, fixed vs extensible slots, timeline/deadline, ugly-guardrails strictness. These shift the render-path call and the MVP cut.

## Mode B re-grill (2026-08-21) — design fixes forced by the Codex gate
Re-grilled Approach A against the Codex brief-gate objections. The design had real holes; fixes:
- **Consistency (was missing):** the recipe pins the Jahia node **UUID + revision**, not just a path; re-render does a freshness check and flags if the referenced asset/component/template changed since capture. Per-page **version stamp** + optimistic locking; v1 = last-writer-wins **with a warning**, not silent overwrite.
- **Publish safety (was missing):** idempotency key per publish; a precondition (expected base revision); verify via `nodeByPath` with retry after the lag; **rollback = re-publish the prior recipe** — cheap precisely because the recipe is the durable truth (a real upside of recipe-as-truth).
- **Accessibility (was missing entirely):** a pre-publish **a11y gate** — alt text on referenced assets, contrast, semantic component output, keyboard/focus, video captions. Treat a11y as part of "premium," not separate.
- **A4:** v1 is explicitly **templated-custom** (constrained), accept "not fully bespoke," and measure adoption over the 10 pages; revisit creative freedom later.
- **Design-gate note (process):** a separate Codex *design* gate would largely repeat the brief gate here — the design = the brief's architecture + one render-path pick, which Codex already stress-tested. Merged, not re-dispatched. (See DOGFOOD-FINDINGS #13.)

## Next in pipeline
writing-plans / the plan-intake → Asana (push needs Asana auth — currently not connected).
