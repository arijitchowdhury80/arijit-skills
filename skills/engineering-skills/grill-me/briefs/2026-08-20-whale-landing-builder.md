# GrillMe brief — Whale landing-page builder
_2026-08-20 · full grill · IN PROGRESS (dogfood)_

## The idea (as stated)
Software to automate building custom, premium, personalized landing pages for big strategic ("Whale") accounts, for marketing campaigns. Today ~6 weeks across design, research, and the web team. Target: minutes. Prototype approved; now building real functionality. Users = marketing team (multi-user, Okta SSO before rollout). 9 page components: 7 change, 2 fixed. This is the PRISM "whale-builder" (React+Vite+TS+Tailwind + Node backend; reads the Jahia component library live — 56 `aant:` components verified earlier).

## Decisions locked (this grill)
- **Vision arc:** internal TOOL now → auto-composition PLATFORM later. v1 = the tool.
- **v1 = configurator + previewer ON TOP OF Jahia (the CMS).** Store the *recipe*, not the rendered page:
  1. **Assets already live in Jahia — the library exists. Whale does NOT build an asset store; it fetches from Jahia.** (Correction 2026-08-20: my earlier "build a tagged library / DAM" was wrong.)
  2. Components = typed slots (schema), not hardcoded HTML. 7 dynamic slots + 2 fixed.
  3. A page = an ordered recipe of {component, Jahia asset reference, copy/field values}; the renderer fetches the referenced assets and produces the live preview.
  - **Persistence strategy (Arijit):** the published/saved page persists as the *recipe* (Jahia references + text). Locally fetched assets are a **temp preview cache**, deleted after publish; revisiting a saved page = re-render from the recipe by re-fetching from Jahia. Recipe is durable; local pixels are disposable.
  - Automation later = a query layer that fills the recipe by Jahia tag/name, not a rewrite.
  - Hard rule: never treat the rendered page as source of truth; the recipe is the truth.

## Council (opening)
- **Advocate:** real, expensive pain (6 weeks, cross-functional bottleneck); validated prototype; clear users; crisp near-term goal (~10 pages by hand).
- **Skeptic:** "make the preview real" is a rebuild, not a feature; render fidelity + fetching Jahia assets across the wire for an external app is the actual hard part; the 6-weeks→minutes number secretly assumes the deferred automation layer.
- **Neutral Analyst:** is v1 testing marketer self-serve (adoption) or render fidelity (tech)? "Security later" has a hard, unnamed deadline once real multi-user + external Jahia access lands.

## Exchange log (working memory — appended every exchange)
1. **Q:** tool or platform? → **A:** tool now, platform later; v1 = tool with platform-ready data model. **Implication:** design the recipe/data model for future auto-compose. **Next:** what makes it platform-ready.
2. **Q:** build a tagged asset library in v1, or per-page upload? → **A (correction):** neither — **assets are in Jahia already; Whale is only a configurator + previewer on top.** **Implication:** no DAM to build; the real work is fetch-from-Jahia + render + recipe persistence; the crux question is Jahia's own capability, not our storage. **Next:** verify Jahia can serve assets to an external configurator/previewer.
3. **Q:** thin client on Jahia (Jahia serves + auths) vs standalone app syncing from Jahia? → **A:** prefer **thin client** (best, most secure) IF feasible; can't choose without feasibility; a marketer getting a Jahia account is acceptable; use Arijit's existing Jahia creds for the test (no key pasted — use the whale-builder repo config). **Implication:** the architecture choice is GATED on Jahia's API surface — research before design. **Next:** research dispatched 2026-08-20 — Jahia API feasibility for a thin external configurator+previewer; report % feasible + gaps + auth/SSO story.
4. **Action:** researcher dispatched on Jahia feasibility. → **Verdict (verified vs Jahia docs + the prism repo):** pure thin-client-on-Jahia is NOT feasible — Jahia auths its own back-office users, not an external app's end users; API token = one server-side identity; public asset delivery needs governance-level security-filter config. **Catch (from verification, not the agent):** the PRISM/whale thread ALREADY decided — `prism/SESSION.md` locks "Hosting: OUTSIDE Jahia, standalone Prism-owned app," reversing a same-day "inside Jahia" call; the agent's "ship inside Jahia" advice rested on the STALE `open-questions.md`. **Current locked architecture (option B):** standalone app reading Jahia via GraphQL through a **server-side token proxy** (static client can't hold the token), preview, publish back as ONE batched GraphQL mutation (read-after-write lag on the cluster). **Implication:** thin-client preference is dead; because Jahia won't auth end users, **Whale runs its own auth → Okta is STRUCTURAL, not "later."** **Stale-doc flag:** prism `open-questions.md` (inside) vs `SESSION.md` (outside) — reconcile. **Next:** confirm acceptance of standalone+proxy; re-scope Okta deferred→foundational.
5. **Correction (full prism/SESSION.md read, session 4, 2026-08-21):** OUTSIDE-Jahia is CURRENT, not re-reversed. The server-side proxy is **already BUILT** (`server/index.mjs` :8799, token server-side) — option B is partially implemented, not just decided. Team already SCOPED security: register under **Algolia Okta + SSO**, "before rollout, not blocking now" — so "Okta structural" is my grill CHALLENGE to that stance, not a missed item. Sharpened challenge: defer the WIRING, but design **auth-aware now** (identity exists from day one) or pay a retrofit. Whale is now its own vault project [[Projects/Whale]]. "Make preview REAL" = fetch real Jahia asset binaries into the preview (today it shows chips/Figma thumbnails, not real binaries).

## Open questions (unanswered — gaps, not filled in)
1. Definition of done: preview pixel-faithful to published, or representative?
2. Build vs buy: why not a locked Webflow/Builder template? (moat or tell)
3. Where do the 6 weeks actually go today — building, or design/research/approvals the MVP doesn't remove?
4. Security tripwire: last safe moment to add Okta; plus how an EXTERNAL app/person authenticates to Jahia.
5. 9-component ceiling: v1 a fixed 9-slot form (rigid) or extensible builder (flexible)?
6. Personal stake: the win FOR Arijit (efficiency story / owned platform / leadership artifact)?
7. Timeline: real deadline or open-ended?
8. UX for non-designers: does the tool prevent ugly, or let marketers ship ugly?
9. **VERIFY (not assume):** does Jahia expose assets/components to an external configurator+previewer via API? Can Whale (external app) fetch assets across the wire, and how does it authenticate? (Known: PRISM read 56 `aant:` components live. Unknown: external-person asset serving + auth.)

## Exchange 6 — CORRECTION (Arijit grilled the grill: "who validated thin-client is impossible? proof?")
I conflated 3 evidence tiers and relayed a note as validated fact. Re-tiered:
- **T1 verified on OUR instance (hard):** reads work (GraphQL + `APIToken` header, 56 components live); reversible write spike worked. **This is ALL that is validated.**
- **T2 vendor-doc claim (documented, NOT tested here):** Jahia SAML/Okta = back-office login not external-app IdP; token = one identity; public asset delivery needs security-filter config. Source = research pass citing Jahia docs.
- **T3 written prior decision (a choice, not a validation):** `prism/SESSION.md` "OUTSIDE Jahia" (reversing a same-day inside call); Arijit does not recall ratifying it.
- **Verdict corrected: there is NO proof thin-client-on-Jahia is technically impossible.** T2/T3 ≠ T1. My earlier "not feasible / verified" was overstated.
- **Next (settle it):** live READ-ONLY capability probe vs the real instance (schema introspection: does it expose asset binary URLs, a render/preview endpoint, draft-workspace queries; what auth the endpoint accepts). Governance/SSO-bridge half = a question for the Jahia team, not introspection.

## Exchange 7 — LIVE PROBE (tested vs tmp-content-eng-algolia.cloud.jahia.com, read-only, 2026-08-20) → T1 facts
- **GraphQL API is AUTH-GATED:** anonymous query → `GqlAccessDeniedException "Permission denied"` (HTTP 200 with errors body). Browse/metadata needs the token server-side → proxy stays. [TESTED]
- **Published asset BINARIES served with NO auth:** `GET <host>/files/live/sites/www/files/ergodyne.webp` → HTTP 200, `image/webp`, 51,984 bytes, identical WITH and WITHOUT token. Browser preview can load real Jahia assets by URL. Research's "can't serve to browser w/o security-filter config" = FALSE for live assets. [TESTED]
- **Asset URL pattern = `/files/live/<jcr-path>`** (bare `<host>/<path>` = 404). [TESTED]
- **Render-through-GraphQL: UNVERIFIED** — schema introspection returned empty (disabled on this instance, or different type name); did NOT prove/disprove a render endpoint. [OPEN]
- **Draft (unpublished) asset access:** not tested (only LIVE). [OPEN]
- **End-user SSO/Okta:** not tested — governance/human half, needs Jahia owners. [OPEN]
- **Impact:** thin-client MORE feasible than the T3 note claimed — real asset preview needs no proxy/no auth. Still deciding A3: the render path (our renderer vs Jahia's) + draft access. The "OUTSIDE Jahia / not feasible" note is contradicted on asset-serving by direct test.

## Exchange 8 — scope of the proof + network blocker (honest)
- The T1 asset-serving proof is exactly **ONE file**: `ergodyne.webp` (image/webp, 51,984 bytes, anon). Only **image** is proven. NOT yet tested: video, component, template, HTML/JS/CSS, and **render**. Do not generalize from one image.
- Attempted the video + render probe twice; my sandbox lost outbound network to the host (known-good webp → HTTP 000, sandbox lifted, still 000). Environment blocker, NOT a Jahia result.
- Queued a background watcher (`scratchpad/jahia-probe-render.txt`) that polls connectivity and runs the video-binary + `/cms/render/live/en<page>.html` test the moment the network returns.
- Still OPEN pending that probe: does a video binary serve anon like the image; does Jahia render a composed page to HTML (the real preview===publish decider for A3).

## Exchange 9 — BUILT the hero vertical slice (tsc-green, live-run handed off)
- Backend `server/index.mjs`: new `GET /api/jahia/file?path=` binary proxy (Range passthrough, locked to ASSET_ROOTS, token server-side).
- `src/manifest.ts`: `assetPath?: string` added to FieldDef.
- `src/App.tsx`: hero preview rewritten to 5 pixel-reconstructed Figma layouts (image+2CTAs / single-col / form-single / form-two-col / kelly-blue) rendering REAL Jahia media (`<img>`/`<video>` via the proxy); `pickAsset` now stores the asset path.
- `src/index.css`: layout + media classes for the 5 variants.
- Verified: backend `node --check` OK; frontend `tsc -b` exit 0. NOT run against live Jahia — my sandbox has no network to the host; live verification handed to Arijit (his machine reaches Jahia).
- This slice, when run, answers empirically: fetch image, fetch video, render faithfully.

## Load-bearing assumptions (ranked by impact × uncertainty — grill top 3 hardest)
- **A3 (TOP):** a faithful "real preview" rendered OUTSIDE Jahia equals the published page (preview===publish). High impact, high uncertainty — Jahia rendering is non-trivial (research). The core technical bet.
- **A4 (TOP):** marketers self-serve to a PREMIUM bar with no design/web review. High impact (whole value prop), high uncertainty (they're not designers; visuals currently rejected).
- **A1 (TOP):** the ~6-week baseline is real and mostly REMOVABLE by software, not inherent approval/creative time. High impact (the ROI story).
- A2: brand assets (hero video, logos, quotes) exist, are findable, and are licensed/approved.
- A6: "minutes" is achievable once assets are on hand (asset supply isn't the real bottleneck).
- A5: ~10 pages is enough proof, and volume justifies building a factory vs. the manual process.
- ⚠ Word-trap: "autonomous" = *self-serve* in MVP, *automated* in end-state — conflating them hides that MVP is deliberately manual.
- ⚠ Pre-processor flagged "architecture settled" — but that was the stale-doc/unverified-Jahia trap (see exchange 4-5). The "settled" bucket is the riskiest.

## Plan intake (seeded strawman — for the plan converger → Asana/Linear)
Workstreams: (1) render engine (recipe → live preview, fetch Jahia assets to temp cache); (2) Jahia integration (asset/component fetch API + auth); (3) the 9-component schema (7 dynamic/2 fixed) + recipe persistence; (4) auth/Okta + external→Jahia access (deferred, must be dated); (5) taxonomy/auto-compose (future platform layer).

## Handoff
Not ready. Grill in progress. Blocking unknown: Jahia external-access feasibility (verify before designing the render/integration workstreams). Then Chairman synthesis → project-plan converger (Asana/Linear) + brainstorming for the render-engine design.


## Exchange 10 — thin-layer LIGHT ARCHITECTURE validated (the actual grill question)
Reframed by Arijit: the point was never build-ability; it was validating LIGHT ARCHITECTURE — can an asset be REFERENCED (not stored locally) and still RENDER. Answer:
- **Images: VALIDATED.** `<img src="<jahia>/files/live/<path>">` renders cross-origin with NO CORS and NO local copy (plain web behavior); grounded by the probe (Jahia serves the image binary anon, HTTP 200 image/webp). 
- **Finding:** for PUBLIC/live assets the thin layer needs NO backend proxy at all — a bare referenced `<img>` works. The `/api/jahia/file` proxy is only needed for NON-public/authed assets. Lightest possible layer confirmed for public assets.
- **Video:** identical `<video src>` reference mechanism; Jahia video-serving still the one untested bit (sandbox network down).
- **Artifact:** `hero-v0-thinlayer.html` — pixel-faithful hero variant 0, hero image referenced by live Jahia URL, self-reporting onerror. Arijit opens it on a Jahia-reachable network to see the referenced render live.

## Exchange 11 — CHAIRMAN SYNTHESIS (Mode A close, 2026-08-21)
Judged on argument strength across the whole grill, not the last thing said.

**What's clearer now (decided):**
- Architecture: standalone app + server-side token proxy reading Jahia; the **recipe** (not the rendered page) is the durable truth; **thin-layer asset reference validated for public images** (T1 tested).
- Scope: v1 = a **manual** configurator + previewer; platform/auto-compose is later. "Autonomous" in MVP = self-serve, not automated.

**What still stands against it (surviving objections — the design must beat these):**
- **A3 (preview===publish):** the render path is unproven. Does the composed page render via our renderer (fast, drift risk) or via Jahia (fidelity, coupling)? Jahia render endpoint UNVERIFIED. The core technical risk.
- **A4 (self-serve to a premium bar):** unproven; marketers aren't designers and the visuals were rejected once.
- **A1 (6-weeks-removable):** the ROI story depends on where the 6 weeks actually go (building vs design/research/approvals). Unquantified.
- Video serving + draft-asset access still untested.

**What needs YOU (human-oracle gaps — flagged, NOT invented):** open lenses 1, 3, 5, 6, 7, 8 — definition-of-done (pixel-faithful vs representative), where the 6 weeks actually go, 9-slot fixed vs extensible, your personal stake, real timeline/deadline, and whether the tool prevents ugly or lets marketers ship ugly. These genuinely gate a confident converger pick; carried forward as open.

**Status:** Mode A CLOSED with gaps. → Codex brief gate → converger (carrying the gaps).

## Exchange 12 — CODEX BRIEF GATE (independent second-model adversary, 2026-08-21)
Ran `codex:codex-rescue` read-only on this brief. It caught gaps the Claude grill missed:
- **Biggest risk = A4 (sharpened):** a manual configurator doesn't remove the *judgment* to hit "premium." Fork — constrain hard → templated, not custom; allow freedom → recreates the design-review bottleneck it claims to kill. The value prop sits on this fork.
- **NEW · "recipe is truth" has NO consistency model** [grill MISSED]: the same recipe re-renders differently after a Jahia asset/component/template changes — possibly between preview and publish. No version pinning, immutable asset revision, or freshness check. Multi-user: no optimistic locking/merge → concurrent edits silently overwrite.
- **NEW · "one batched mutation" ≠ safe publish** [grill MISSED]: no atomicity across nodes, no idempotency key, precondition, or rollback; read-after-write lag can't tell delay from failure.
- **Auth/attribution:** one shared server-side token collapses marketer identity + audit unless an authz/audit layer is designed now.
- **A1 ROI unsupported (agrees):** decompose the 6 weeks by activity vs waiting before claiming it's removable.
- **NEW MISSED DIMENSION · Accessibility** [whole lens missing]: no semantic structure, keyboard/focus, contrast, video captions, or a11y gate before publish. Compliance + brand risk exactly where human review is removed.
Cross-model: A4/A3/A1 raised by BOTH models → prioritize (not proof). The 3 NEW items are Codex-only — genuine foreign-model value.
