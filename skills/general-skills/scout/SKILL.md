---
name: scout
description: Use Scout to scrape, crawl, extract, screenshot, or prepare Algolia-ready product records from public websites. Scout is a standalone Crawl4AI-based package that can run as a CLI or a local HTTP service at http://localhost:8421. Invoke Scout when web content needs JavaScript rendering, sitemap discovery, multi-page crawling, structured extraction, PDF text extraction, product catalog crawling, or durable run artifacts. Use it instead of raw curl/WebFetch for company research, careers/investor pages, product catalogs, and demo data preparation.
layer: 0-infrastructure
type: server-backed
server_port: 8421
health_check: "curl -s $SCOUT_HOSTED_BASE_URL/health"
start_command: "scout serve"
requires_install: true
version: 2.0.0
---

# Scout

Scout is a standalone web scraping and product intelligence platform built on
Crawl4AI. This skill is only the agent playbook. Scout also works directly from
terminal, Docker, HTTP, and Python.

## Resilient Fetch — the default front door (`sfetch`)

For general page content, **do not call `/scrape` or WebFetch directly.** Use the
resilient wrapper. It is Scout-first with an automatic fallback chain and a durable
log, and it never falls back silently.

```bash
~/.claude/skills/scout/bin/sfetch "<url>"
# optional: --content-out /path/to/file.md   --no-serve
```

What it does, in order: preflight `/health` (if down, tries `scout serve`, else
falls back) → Scout `/scrape` (per-domain params from config) → **judge** the result
(`success==true` AND 2xx AND `quality_score >= 0.30` AND markdown length `>= 200`
AND not a timeout) → **one retry** with escalated params (`use_js`, delay,
redirect-follow, `respect_robots_txt=false` for entitled domains, bumped timeout) →
**curl** simple-static branch → durable log. Redirecting roots (e.g. a `302` to a
content path) are followed automatically on the retry.

**The last line of stdout is always a JSON verdict.** Act on `outcome`:

| `outcome` | What happened | What YOU (the agent) must do |
|---|---|---|
| `OK` | Content fetched. `provider` = `scout` / `scout-retry` / `curl-fallback`. `content_path` has the markdown. | Use the content. If `provider=curl-fallback`, note it's raw HTML, not cleaned. |
| `ESCALATE_BROWSER` | SPA / robots-blocked-not-entitled / interactive / SPA-timeout. Scout+curl can't do it. | Drive the in-app browser (or Chrome) to fetch it. **Tell the user Scout failed, why, and that the browser was used.** |
| `ESCALATE_WEBFETCH` | Last resort. Scout down or hard-failed and curl insufficient. | Use WebFetch. **Label the result as possibly a shell/incomplete, and tell the user Scout failed and WebFetch was the fallback.** |

**Never silent.** Every fallback/escalation prints a `NOTICE:` line to stderr and a
`notice` field in the verdict. When you fall back, your reply to the user must say
**what failed, why, and what was used instead** — this is a hard rule, not a nicety.

### Durable fetch log (canonical location)

`~/.scout/fetch-log.jsonl` — append-only JSONL, one attempt per line. **Not `/tmp`.**
Fields: `timestamp` (UTC ISO), `url`, `domain`, `provider`, `success`, `status`,
`quality`, `duration_ms`, `robots_off`, `fallback_used`, `note`. Greppable; this is
the data source for the weekly review loop.

### Config (per-domain hardening)

`~/.scout/fetch-config.json`:
- `robots_off_domains` — domains we are **entitled** to read where `respect_robots_txt`
  is flipped off (e.g. `algolia.frontify.com`). Entitlement is a human judgment.
- `known_hard_browser_domains` — Scout is skipped entirely; go straight to browser.
- `domain_overrides` — per-domain Scout params (`use_js`, `delay_before_return_html`,
  `wait_for`, `timeout_ms`, `retry_timeout_ms`).

**Frontify (proven 2026-08-19):** `algolia.frontify.com` needs robots-off (entitled)
+ redirect-follow (`/` → `/document/1`) + `use_js` + `delay_before_return_html:4`.
That renders real brand-guide content in ~7.5s at quality 1.0. Do **not** add
`wait_for:css:#main` — that selector never settles and reintroduces a 2-min hang;
`delay` is the safe render lever for this SPA.

**Asset-URL harvest (images/backgrounds) needs `raw_html`, not `sfetch`.** `sfetch`
returns cleaned markdown, which drops the CDN URLs. To pull assets, call `/scrape`
directly but ALWAYS **bounded**: `use_js:true`, robots-off, `timeout_ms:30000`,
`formats:["raw_html"]`, plus a `wait_for` on an element that ACTUALLY renders
(`img[src*="ffycdn"]`). Verified 2026-08-19: returns the full doc + 233
`media.ffycdn.net/eu/algolia-brand/<id>.png` URLs in ~12s; download the files with
plain `curl` (`?width=N` for thumbnails). NEVER call `/scrape` unbounded (no
`timeout_ms`): it waits on network-idle a live SPA never reaches and hangs ~220s.
That 220s hang was operator error (unbounded raw call), not a Scout limit.

### Weekly review loop (scheduler-enforced, not manual)

A scheduled task (`scout-fetch-review`, Mondays 09:00 local, via the scheduled-tasks
mechanism) runs:

```bash
~/.claude/skills/scout/bin/scout-fetch-review --days 7 [--apply]
```

It surfaces failure patterns (robots-blocking domains, hanging SPAs, timeouts) and
feeds them back into `fetch-config.json`. It auto-applies only unambiguous
`known_hard_browser_domains` additions; `robots_off` additions require confirmed
entitlement (never auto). Failures become fixes, not silent retries.

## Health Check

Always check whether the local service is running before HTTP calls:

**Scout runs HOSTED on Arijit's VPS at `$SCOUT_HOSTED_BASE_URL`. Load it first: `set -a; . ~/.config/arijit-skills/local.env; set +a`. It is never on localhost.**
Do not conclude "Scout is down" from a dead `localhost:8421`.

```bash
curl -s $SCOUT_HOSTED_BASE_URL/health
# Hosted scrape (Bearer key from env SCOUT_HOSTED_API_KEY):
curl -s -X POST $SCOUT_HOSTED_BASE_URL/v1/hosted/scrape \
  -H "Authorization: Bearer $SCOUT_HOSTED_API_KEY" -H "Content-Type: application/json" \
  -d '{"url":"https://example.com","formats":["markdown"],"timeout_ms":30000}'
```

`bin/sfetch` defaults to the hosted URL. If `SCOUT_HOSTED_API_KEY` is not set it falls back to curl and says so.
The localhost examples below are for a local developer install only.

If it is not running:

```bash
scout serve
```

All HTTP endpoints except `/` and `/health` require:

```text
X-API-Key: dev-key
```

Use `$SCOUT_API_KEY` instead when configured.

## When To Use Scout

Use Scout for:

- JS-rendered pages that basic fetch tools miss
- URL discovery before scraping
- Multi-page section crawls
- PDFs that need text extraction
- Product catalog crawling and Algolia-ready records
- Company pages: about, leadership, careers, investor relations
- Durable run artifacts instead of hidden `/tmp` files

## Front Doors

### CLI

Use CLI for standalone terminal work. It does not require `scout serve`.

```bash
scout scrape https://example.com/about
scout map https://example.com --pages 200
scout crawl https://example.com/careers --depth 2 --pages 30
scout products "men shirts" --site example.com --output-dir ./scout-runs/men-shirts
```

### HTTP

Use HTTP when another tool or agent needs a stable local service.

```bash
curl -s -X POST http://localhost:8421/scrape \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${SCOUT_API_KEY:-dev-key}" \
  -d '{"url": "https://example.com/about", "use_js": true}'
```

## Core Pattern

For most web research:

1. Map the domain.
2. Filter URLs to the relevant section.
3. Scrape or crawl those URLs.
4. Preserve source URLs in the final answer.

```bash
curl -s --max-time 60 -X POST http://localhost:8421/map \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${SCOUT_API_KEY:-dev-key}" \
  -d '{"url": "https://company.com", "max_pages": 200}'
```

## Product Catalog To Algolia

Use `/products` or `scout products` when the user asks for products, catalog
records, demo data, PDP/search data, or Algolia indexing prep.

Prefer explicit target sites. If the user says only "Scout Estee Lauder", use
`--site esteelauder.com` if obvious; otherwise ask for the target domain.

CLI:

```bash
scout products "top products" \
  --site esteelauder.com \
  --limit-per-category 10 \
  --max-categories 10 \
  --output-dir ./scout-runs/estee-lauder
```

HTTP:

```bash
curl -s --max-time 180 -X POST http://localhost:8421/products \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${SCOUT_API_KEY:-dev-key}" \
  -d '{
    "query": "top products",
    "site": "esteelauder.com",
    "limit_per_category": 10,
    "max_categories": 10,
    "output_dir": "./scout-runs/estee-lauder",
    "persist": true
  }'
```

Product runs write:

```text
manifest.json
urls.json
extracted/products.raw.jsonl
algolia/products.json
algolia/products.ndjson
algolia/settings.json
report.md
```

Use `algolia/products.json` for inspection and `algolia/products.ndjson` for
bulk indexing pipelines.

## Company Intelligence Playbooks

### About / Company

Map first, then scrape likely about pages:

```bash
scout map https://company.com --pages 200 --pattern about
scout scrape https://company.com/about --js
```

Extract mission, founding, headquarters, product summary, and source URL.

### Leadership

```bash
scout map https://company.com --pages 200
scout scrape https://company.com/about/leadership --js
```

If markdown is sparse, request raw HTML:

```bash
curl -s -X POST http://localhost:8421/scrape \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${SCOUT_API_KEY:-dev-key}" \
  -d '{"url": "https://company.com/about/leadership", "use_js": true, "formats": ["raw_html"]}'
```

### Careers

```bash
scout crawl https://company.com/careers --depth 2 --pages 30 --pattern careers --js
```

### Investor Relations

```bash
scout map https://company.com --pages 200 --pattern investor
scout scrape https://company.com/investors --js
```

### PDFs

Pass direct PDF URLs to scrape:

```bash
scout scrape https://company.com/reports/annual-report.pdf
```

## Error Handling

| Symptom | Fix |
|---|---|
| Connection refused | Run `scout serve` |
| HTTP 403 | Add `X-API-Key` header |
| Sparse markdown | Retry with `use_js=true` or `--js` |
| Content still missing | Add `wait_for` selector or request raw HTML |
| Product run writes nowhere | Pass `--output-dir` or set `"persist": true` with `output_dir` |

## Answering Users

When returning scraped results, include:

- What Scout command or endpoint was used
- Where artifacts were written, if any
- Source URLs
- Any extraction caveats, such as missing JSON-LD or sparse page content
