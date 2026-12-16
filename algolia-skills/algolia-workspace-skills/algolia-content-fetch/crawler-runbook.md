# Crawler Army — RUNBOOK (skill source of truth)

**Purpose:** repeatable process to enrich/populate an Algolia index with deep body content by spawning a PARALLEL fleet of native Algolia Crawlers, one per content shard, then merging (fill-only) into a `_v2` index. This doc IS the seed for two future skills: (1) **seeder-builder** (read sitemaps → produce the shard/URL list), (2) **crawler-army** (feed seeder → spawn crawlers → concurrent reindex → parallel merge). Records the runbook AND every failure→root-cause→fix so the skill never repeats them.

## Architecture (parallel + integrity-safe)
```
seeder (shards[])  ──▶  army: N crawlers, one per shard, CONCURRENT reindex
   each shard: own pathsToMatch (disjoint) + own staging index AC2_WWW_CRAWLED_{key}
   wall-clock = slowest shard, not the sum
        │
        ▼
merge (fan-out workers, partitioned by shard, disjoint objectIDs):
   clone canonical AC2_WWW_MULTI_NEURAL → AC2_WWW_MULTI_NEURAL_v2 (once)
   per staging record: objectID_canonical = sha1(relative path); partialUpdate v2 (FILL ONLY, never delete)
        │
        ▼
validate (v2 count==canonical, body-fill rate) → promote (gated) → events phase (analytics/neural)
```
**Integrity invariants:** disjoint pathsToMatch (no double-crawl) · each crawler owns its staging index (atomic swap is per-index, no cross-crawler clobber) · merge is fill-only partialUpdate into a v2 clone (canonical never mutated) · workers partition by shard (disjoint objectID sets, no write races).

## Crawler REST API — verified read-receipt (base `https://crawler.algolia.com/api/1`, Basic auth `base64(CRAWLER_USER_ID:CRAWLER_API_KEY)`)
| Op | Method + path |
|---|---|
| list crawlers | `GET /crawlers?itemsPerPage=100` |
| get + config | `GET /crawlers/{id}?withConfig=true` |
| create | `POST /crawlers`  body `{name, config}` |
| patch config | `PATCH /crawlers/{id}/config`  body = config |
| reindex (full crawl) | `POST /crawlers/{id}/reindex` |
| crawl specific urls | `POST /crawlers/{id}/urls/crawl`  body `{urls:[]}` — ONLY after ≥1 reindex |
| status | `GET /crawlers/{id}` → `{reindexing, running, lastReindexEndedAt}` |
| url stats | `GET /crawlers/{id}/stats/urls` |
| test extractor | `POST /crawlers/{id}/test`  body `{url, config}` (inline, non-mutating) |

## FAILURES → ROOT CAUSE → FIX (embed these in the skill)
1. **`recordExtractor must be a valid object` (400 on create/test).**
   Root cause: function fields cannot be raw JSON strings. Wire format is an object.
   FIX: send `recordExtractor: { __type: 'function', source: '<fn source string>' }`. (Discovered by inspecting a stored PROD config via GET ?withConfig=true.)
2. **`urls/crawl` → 400 `This endpoint is only enabled once a reindex has been run`.**
   Root cause: targeted URL crawl requires the crawler to have completed ≥1 full reindex.
   FIX: first run `POST /reindex` (bound the initial crawl with `maxUrls` for a smoke). Use `urls/crawl` only for later incremental top-ups.
3. **Staging index shows `n=0` for the whole crawl, then jumps to full count.**
   Root cause: Algolia Crawler does an ATOMIC reindex — crawls into a temp index, swaps at completion. Records are invisible until `reindexing` flips `false`.
   FIX: poll `GET /crawlers/{id}` for `reindexing===false` (do NOT poll record count as progress). Use `stats/urls` for live crawl progress.
4. **objectID mismatch risk (would create dupes instead of enriching).**
   Root cause: canonical `objectID = sha1(relative path)` (e.g. sha1('/doc/integration')); crawler `url` is absolute.
   FIX: extractor emits `objectID = url.pathname` (relative) + `url = pathname`; MERGE computes `sha1(pathname)` in node to map to canonical objectID. Never hash inside the extractor (sandbox has no crypto).
5. **Delete-on-reindex could wipe the benchmark.**
   Root cause: a crawler pointed at an index it doesn't fully own may drop unseen records on atomic swap.
   FIX: crawlers write ONLY to their own `AC2_WWW_CRAWLED_{key}` staging indices; canonical is enriched via a separate fill-only merge into a `_v2` clone. Never point a crawler at canonical.

## Extractor doctrine (per shard)
Strip boilerplate (`nav,header,footer,aside,script,style,[role=navigation],[role=banner],.sidebar,.breadcrumb`). Emit ONE record per URL: `{objectID:path, url:path, title, h1, metaDescription, body}`. `body` = cleaned `main` text (fallback `article/[role=main]/.content`). Proven lift on /doc: 56-char stub → 572–9,602-char body (17–170×). Per-shard selectors may differ (blog uses `article`, customer stories different) — tune per shard, capture in shards config.

## Runbook (commands)
1. `node scripts/setup/enrich/army.mjs create` — create/patch all shard crawlers (idempotent by name).
2. `node scripts/setup/enrich/army.mjs reindex` — trigger concurrent reindex on all shards.
3. `node scripts/setup/enrich/army.mjs poll` — poll all shards until `reindexing=false`; report per-shard record counts.
4. `node scripts/setup/enrich/merge.mjs` — clone canonical→v2 (once) + parallel fill-only merge by objectID; log per-shard fill-rate.
5. `node scripts/setup/enrich/validate.mjs` — v2 count==canonical, body-fill %, re-profile.

6. **Non-doc shards under-cover from a single startUrl (blog found ~2 of 923).**
   Root cause: link-following from one landing page misses JS-paginated / non-linked pages; only `doc` (sitemap-driven) covered properly.
   FIX: give every shard a SITEMAP. algolia.com exposes `https://www.algolia.com/sitemap-lang.xml` (all English URLs); non-doc shards crawl that sitemap and rely on disjoint `pathsToMatch` to filter to their section. `doc` keeps `/doc/sitemap.xml` (docs aren't in the main site sitemap). LESSON for the seeder-builder skill: **always resolve the target's sitemap(s) first; never rely on startUrl crawling for coverage.**

7. **Customer Stories only ~2× depth lift (269→588) while blog/dev/resources got 50–130×.**
   Root cause (suspected): customer story pages render body via JS; the static extractor captured only the summary/intro. Not broken (96% matched/enriched) — just shallow.
   FIX (to try): per-shard `renderJavaScript:true` was set, but selector may miss the story body container; tune the customers extractor selector (inspect a live page) + confirm renderJS. LESSON: per-shard extractor tuning is required; a generic extractor is a starting point, not final. Validate depth per shard, not just match-rate.
8. **Transient `ENOTFOUND crawler.algolia.com` killed the whole poll watcher (exit 1).**
   Root cause: a single unhandled `fetch` rejection on a momentary DNS blip crashes a long-running poll loop; the crawls themselves (server-side) were unaffected.
   FIX: wrap crawler-API `fetch` in retry-with-backoff (4 tries) AND wrap each poll iteration in try/catch so a blip skips a tick instead of crashing. LESSON for the skill: every long-running watcher MUST be network-fault-tolerant; never let one failed request end the loop.

9. **doc crawl coverage ~42% (1,741/4,177).**
   Root cause: canonical index is a Feb-2026 mirror; 881 doc URLs now 404 + 1,901 serve non-HTML → uncrawlable. Data staleness, not crawler fault.
   FIX: accept partial, or re-map moved URLs. LESSON: enrichment coverage is capped by the freshness of the URLs in the index being enriched — report the stale/404 rate.
10. **~46% of enriched bodies (1,513/3,260) polluted with page-chrome (algolia.com facet/search widget: "Show All Other Types Other (62) Customer Stories (83)…").**
   Root cause: (a) the generic extractor's `$('body')` fallback (used when `main` < 200 chars) grabs the whole static shell incl. the search widget; (b) on `renderJavaScript:false` pages whose content is JS-injected, `main` is empty pre-render → fallback fires → junk. The widget isn't caught by the nav/aside/sidebar strip list.
   FIX (to apply, then re-crawl): REMOVE the `$('body')` fallback (return [] instead — no body beats junk body); add the facet-widget container to the strip list (inspect a polluted page for its selector); set `renderJavaScript:true` for shards whose real content is JS-rendered. Re-crawl → atomic swap replaces. LESSON: never fall back to full-page text; validate body CLEANLINESS (not just length) on a sample before merging — a long body can be 100% chrome.
11. **v2 is keyword-mode, not neural — retrieval relevance weak; not the production path.**
   Root cause: `operationIndex copy` does not carry `mode:neuralSearch` (neural needs events-activation, 412s on a fresh index). So the definitive answer-quality A/B (neural v2 vs neural canonical) can't run on a keyword v2.
   FIX: phase-2 events replay (`seed_neural_events.mjs` pattern) to activate neural on v2, THEN run the agent+rubric A/B.

12. **`reindex` returns 500 when the crawler is `running=true` (active tail after a prior crawl).**
    Root cause: a crawl can leave the crawler in `running=true, reindexing=false` (incremental tail); reindex is rejected.
    FIX: `POST /crawlers/{id}/pause` → wait until `running=false` → `POST /reindex`. LESSON: always pause-then-reindex when re-running an existing crawler.

## Hardened-extractor validation (before re-crawl)
- blog (was 100% junk) → **26,805 ch clean** ✅ ; customers/kiko → 588 clean ; developers → 432 clean ; doc/integration → 572 clean. Junk eliminated (root: `$('body')` fallback + over-broad `[class*=search]` strip — both removed). renderJS:false kept (static content, faster); rare JS-only pages (e.g. /doc/.../what-is-algolia) return empty — accepted.

13. **`.first()` content selector grabbed a teaser, not the full body (customers/developers looked thin).**
    Root cause: content is split across multiple `.algoliaRichText` blocks; `.first()` picked a small one.
    FIX: pick the LARGEST clean text block among content selectors. (Note: customers/developers are ALSO genuinely thin by data — largest-block confirmed ~190-588ch is the real content, not a miss.)
14. **Low doc coverage looked like a crawl failure — it was a MERGE URL-drift bug (my side, not the site).**
    Root cause: canonical is a Feb-2026 snapshot; Algolia restructured /doc URLs since (e.g. `/doc/guides/getting-started/what-is-algolia` → `/doc/guides/get-started`; thousands of `/doc/libraries/{lang}/v{N}/methods/...` → 308-redirected). The crawl extraction was CLEAN and deep (AC2_WWW_CRAWLED_doc: 1852/1895 deep, 2 empty, junk=0), but merge used `partialUpdateObjectNoCreate` keyed to STALE canonical objectIDs → dropped clean current bodies whose new path didn't match.
    FIX: merge with `partialUpdateObject` (create-enabled) + tag created records with their `source`/`language_code` → current clean content lands regardless of drift. Result: doc withBody 951→1893 (= full current-site coverage; current docs = 878 pages per /llms.txt, 1859 in sitemap). EVIDENCE: 10/10 sampled body-less doc canonical URLs return 308 redirects (stale library-ref pages). The residual gap vs the 4177 canonical count is benchmark staleness, NOT a crawl/extraction defect.
    LESSON: when enriching a snapshot index by URL, the snapshot's URLs drift from the live site — key by create-enabled merge (+ optional redirect-resolution), and measure coverage against the CURRENT site page count, not the stale index count.

## FINAL clean state (post-fix, 2026-07-01)
v2 = 8,353 records, junk=0 all sources. withBody / median: Documentation 1893 (100% of current site) /2615 · Blog 854 (92%) /8554 · Developers 284 (98%) /193(data-ceiling) · Resources 276 (78%) /322(bimodal) · Customer Stories 75 (90%) /225(data-ceiling). Support native-deep (not crawled). Extraction proven clean + deep; thin sources are genuine data reality.

15. **Developers `body` sometimes holds an ADJACENT code-exchange card's text (~10%+ mismatch).**
    Root cause: `/developers/code-exchange/` listing/detail pages place sibling cards near the main content; the largest-block heuristic occasionally grabbed a neighbor's text. Extraction is otherwise clean.
    FIX (open, next crawl pass): tighter per-page content anchor for developers; meanwhile the Technical prompt defends against it (trust `description`, verify `body` matches title). Not a blocker — Developers is a pointer-grade source anyway.
16. **"Careers" (Greenhouse job postings) pollute Website + Other as the LONGEST bodies (7-8k chars) but are not marketing content.**
    Root cause: job-req HTML is long; length-based heuristics over-credit it. Careers = 9% of Website, 55% of Other.
    FIX (open): add a Careers/greenhouse exclusion to the marketing shards' pathsToMatch/extractor; meanwhile the Marketer prompt calls out the "Careers trap" explicitly. Not a blocker.

17. **Crawler create 400 `internet.custom.domainAllowed` — "The domain X is not allowed."** (hit 2026-07-01 provisioning algolia-central.vercel.app)
    Root cause: Algolia Crawler enforces a per-account **verified-domain allow-list** (anti-abuse). `startUrls`/`sitemaps`/`pathsToMatch` whose domain isn't verified are rejected at create/patch. `www.algolia.com` worked only because `algolia.com` is already verified on the account.
    FIX: verify the domain first — **Crawler dashboard → Domains → Add domain → verify via meta tag / DNS TXT / HTML file** (proves ownership). There is **NO public API** to add+verify a domain (`GET /domains` works and lists verified ones; `POST /domains`, `PUT /domains/{d}`, `POST /domains/{d}/verify`, `GET /applications/{app}/domains` all 404). So domain onboarding is a one-time manual gate per new corpus.
    PREVENTION (in the skill/provisioner): **pre-check `GET /crawlers/api/1/domains` and fail fast** with the verified list + fix instructions before attempting create — never surface the raw 400. New-corpus onboarding checklist step 0 = "is the domain verified for this app's crawler? If not, verify in dashboard first." Note: the crawler key can span multiple appIds; wildcards like `*.netlify.app` are allowed (so a netlify-hosted corpus under a wildcard-verified app needs no per-domain step).

## Specialist prompt rewrite (data-grounded, 2026-07-01) — DONE
4 analysis agents (fresh contexts) each pulled ≥100 enriched records, analyzed real structure, drafted the prompt. All 4 `scripts/setup/honed/instructions_*.md` rewritten to the NEW data reality:
- **support** (v-honed): structure-follows-the-hit — single-answer FAQ (88%) vs multi-section guide (12%); stop forcing the 5-step template (was inventing causes). Uses `hierarchicalCategories.lvl1="FAQs"` signal.
- **technical** (v3): Documentation now DEEP → Mode A (teach from `body`, median ~2,375ch); Developers/Customer-Stories → Mode B evidence-grade, with defenses for the Developers body-mismatch + the 15% Customer-Stories dup-description defect.
- **marketer** (v3): Blog now deep (~9,200ch) → long-form; Resources teaser; Website/News point-and-frame (stat often in TITLE); explicit "Careers trap."
- **academy** (v3): catalog-only; curate by `hierarchicalCategories.lvl0` (real 26-value taxonomy), not `category`; handle title-only SCORM entries.

## Status log
- 2026-07-01: smoke proven — 1 crawler, 45 /doc pages, staging deep (3k–9.6k chars). Pipeline end-to-end validated.
- 2026-07-01: ARMY v1 — 5 concurrent shard crawlers (doc/blog/developers/resources/customers) created + reindexing in parallel. Confirmed parallelism (doc raced ahead). Caught coverage failure #6 mid-run → patched configs with site sitemap. Re-reindex non-doc shards for full coverage, then merge.
