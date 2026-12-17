---
name: cost
description: "Use when the user wants to see their Codex session token usage or API cost computed from local .jsonl files (e.g., 'how much have I spent today', 'show usage for last 7 days'). Do NOT use for general questions about API pricing, scheduling costs, or infrastructure cost analysis."
argument-hint: '/cost 24h | /cost 7d | /cost 30d | /cost 90d | /cost monthly | /cost all | /cost session | /cost --no-color'
allowed-tools: Bash
user-invocable: true
---

# Cost / Usage Skill

No configuration required. Works for both API plan and Max subscription accounts.

## Step 1 — Argument mapping

Parse what the user typed after `/cost`:

| User input | Pass to script |
|---|---|
| (nothing) | `24h` |
| `this session` or `session` | `session` |
| `today` / `24h` / `last 24 hours` | `24h` |
| `7d` / `7 days` / `last 7 days` / `week` | `7d` |
| `30d` / `30 days` / `last 30 days` / `month` | `30d` |
| `90d` / `90 days` / `quarter` | `90d` |
| `monthly` / `by month` | `monthly` |
| `all` / `all time` / `total` | `all` |
| `--no-color` | append `--no-color` flag (pipe-safe output) |

## Step 2 — Run

```bash
python3 ~/.agents/skills/cost/cost-analyzer.py <resolved-argument> --no-color
```

Capture the output and print it verbatim inside a fenced code block in your response so it is visible without expanding the tool result. Do not summarize or reformat it.

## What the output shows

Every view always includes:
- Per-session breakdown with colored spend bars
- **API-equivalent value** (token math at Anthropic list rates — actual charge if on API plan)
- **Cost context block**: same dollar figure labeled for all three plans (API / Max $100 / Max $200), clearly marked as benchmark (not a charge) for subscription plans
- **Rate limit pressure**: peak messages in any 5-hour rolling window vs. published Max plan limits (225/5hr for $100 plan, 900/5hr for $200 plan), with color-coded bars
