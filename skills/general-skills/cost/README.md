# `/cost` — Claude Code Token Cost Tracker

A skill for Claude Code that tells you exactly how much you've spent on AI — per session, per day, per week, or since you started.

## The Problem

Claude Code (and AI agents in general) rack up token costs fast — especially when you're running multi-agent tasks, long context sessions, or heavy cache usage. The built-in `/cost` command only shows you the *current session*. There's no way to ask "how much did I spend this week?" or "what did March cost me?"

This skill fixes that.

## What It Does

```
/cost              → last 24 hours (default)
/cost 24h          → last 24 hours
/cost 7d           → last 7 days
/cost 30d          → last 30 days
/cost 90d          → last 90 days
/cost monthly      → month-by-month breakdown, all time
/cost all          → grand total since day one
/cost session      → current session only
```

Example output for `/cost monthly`:

```
============================================================
  CLAUDE CODE COST — MONTHLY BREAKDOWN
============================================================

  Month        Sessions   Messages       Output     Cost
  -------------------------------------------------------
  2026-02            64     27,889      102,881 $8,582.47
  2026-03           552     52,257    8,395,228 $32,187.92
  2026-04            62     12,928    3,425,811 $7,799.69
  -------------------------------------------------------

  GRAND TOTAL:  $48,570.09
============================================================
```

## How It Works

Anthropic stores every Claude Code conversation locally at:
```
~/.claude/projects/<project-dir>/<session-id>.jsonl
```

Each assistant message in those files includes token counts:
`input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`

The script reads all those files, filters by your requested time window, applies Anthropic's current pricing ($3/$15 per million tokens input/output), and aggregates the results. **No API call needed — fully offline.**

## Installation

### 1. Create the skill directory

```bash
mkdir -p ~/.claude/skills/cost
```

### 2. Download the two files

Place both files in `~/.claude/skills/cost/`:
- `SKILL.md` — tells Claude Code how to interpret `/cost` arguments
- `cost-analyzer.py` — the Python script that does the calculation

### 3. That's it

Type `/cost monthly` in any Claude Code session. It picks up automatically — no restart needed.

## Requirements

- Claude Code (any version)
- Python 3 (pre-installed on macOS/Linux)
- No external dependencies

## Notes

- Costs are estimates using Anthropic's list pricing. If you're on a Pro/Team plan with different rates, results will vary.
- Cache read tokens are counted at the same rate as input tokens in this script (conservative estimate).
- Only main session files are counted; subagent sessions are not double-counted.

## Files

| File | Purpose |
|------|---------|
| `SKILL.md` | Claude Code skill definition — argument parsing + execution instructions |
| `cost-analyzer.py` | Python script — reads `.jsonl` files, calculates and displays cost |
