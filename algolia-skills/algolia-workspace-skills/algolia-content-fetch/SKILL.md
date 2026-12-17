---
name: algolia-content-fetch
description: Use when you need to populate or enrich an Algolia index with content fetched from a website, docs site, or git repo — e.g. "crawl X into Algolia", "index these docs", "build a search corpus from this site", "fetch a prospect's docs for a grounded agent". Covers both domains you own (native Algolia Crawler) and third-party sites you don't own (self-fetch + index, bypassing the crawler's domain-ownership gate).
---

# Algolia Content Fetch

## Overview
Get content into an Algolia index for search/RAG. **The single most important decision: do you own the domain?** Algolia's native Crawler refuses any domain you haven't verified ownership of (anti-abuse) — so a prospect's site can never be natively crawled. The fix: for un-owned corpora, **fetch the pages yourself and push records via the indexing API** — no domain gate applies to indexing.

## Decision — pick the engine first

```dot
digraph { rankdir=LR;
  "Do you OWN the domain\n(can add DNS/meta/file)?" [shape=diamond];
  "Native Crawler\nprovision.mjs" [shape=box];
  "Is it a git repo\nof markdown?" [shape=diamond];
  "Git ingester\ningest_git_docs.mjs" [shape=box];
  "Self-fetch site\ningest_site.mjs" [shape=box];
  "Do you OWN the domain\n(can add DNS/meta/file)?" -> "Native Crawler\nprovision.mjs" [label="yes"];
  "Do you OWN the domain\n(can add DNS/meta/file)?" -> "Is it a git repo\nof markdown?" [label="no"];
  "Is it a git repo\nof markdown?" -> "Git ingester\ningest_git_docs.mjs" [label="yes"];
  "Is it a git repo\nof markdown?" -> "Self-fetch site\ningest_site.mjs" [label="no"];
}
```

| Corpus | Engine | Why |
|---|---|---|
| Domain you own/verified (e.g. your own site) | `scripts/provision.mjs` | Managed native Algolia Crawler; render + sitemap + atomic reindex |
| Public git repo of `.md` docs | `scripts/ingest_git_docs.mjs` | Clone → parse markdown → index. Cleanest; no crawl |
| Any docs site you don't own | `scripts/ingest_site.mjs` | Self-fetch (prefers `llms.txt` + `.md` twins) → index. No domain gate |

## Quick reference (run with `--help`-style args in each script header)
```bash
# 1. OWNED domain — one-click native crawler (pre-checks domain allow-list, auto-detects JS/sitemap)
node scripts/provision.mjs --url https://yoursite.com/docs --domain yoursite.com

# 2. GIT markdown docs (clone first: git clone --depth 1 <repo> data/<name>)
node scripts/ingest_git_docs.mjs --repo data/<name> --subdir docs --source <Name> \
     --index ACS_CORPUS --urlbase https://github.com/<org>/<repo>/blob/main/docs

# 3. UN-OWNED docs site — prefers llms.txt + .md twins
node scripts/ingest_site.mjs --llms https://site.com/llms.txt --source <Name> --index ACS_CORPUS
```
All three read `.env.local` (`ALGOLIA_APP_ID`, `ALGOLIA_ADMIN_API_KEY`; native crawler also needs `CRAWLER_USER_ID`, `CRAWLER_API_KEY`). One index + a `source` facet across engines → federated corpus + per-source scoping later.

## Hard-won rules (full detail: `crawler-runbook.md`)
- **Domain allow-list gate (native crawler only).** Create 400 `internet.custom.domainAllowed` = domain not verified for the account. `GET /crawlers/api/1/domains` lists verified ones; there is **NO API** to add one (`POST/PUT /domains` 404) — verify in the Crawler **dashboard** (meta/DNS/file). `provision.mjs` pre-checks and fails fast. If you don't own the domain, **stop and use self-fetch** — you cannot verify someone else's domain.
- **Check `llms.txt` first for any docs site.** Modern doc sites publish `llms.txt` (a markdown index) and often a clean `.md` twin of every page — fetch those, skip HTML scraping/JS-render entirely. `ingest_site.mjs` does this automatically.
- **Sitemap before startUrl.** A single startUrl under-covers JS-paginated sites (RUNBOOK #6). Resolve robots.txt + `/sitemap*.xml` first. Beware SPA catch-alls that 200 every path with the app shell (not a real sitemap — check content-type/`<urlset>`).
- **JS-rendered = tiny static body.** If the raw HTML strips to <800 chars, content is client-rendered → the native crawler needs `renderJavaScript:true` (`provision.mjs` auto-detects). For self-fetch, prefer the `.md` twin over rendering.
- **Extractor: no `$('body')` fallback** (returns page chrome) and pick the **largest clean block** (`.first()` grabs a teaser) — RUNBOOK #10/#13.
- **Neural is phase 2.** All three engines land a **keyword** index. Natural-language queries ("how do I…") fail on keyword (stop-word AND-match → 0 hits). For NL/RAG quality, activate NeuralSearch via events replay (RUNBOOK #11) after the corpus lands.

## Common mistakes
- Trying to native-crawl a prospect/third-party site → 400 domainAllowed. Use self-fetch.
- Trusting a `sitemap.xml` that returns HTTP 200 — verify it's real XML, not an SPA shell.
- Judging a corpus by keyword search and concluding retrieval is broken — it's keyword mode; NL needs neural.
- Re-running a native reindex while the crawler is `running` → 500. Pause first (RUNBOOK #12).
