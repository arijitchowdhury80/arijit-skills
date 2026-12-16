---
name: "source-command-session"
description: "Migrated source command `session`"
---

# source-command-session

Use this skill when the user asks to run the migrated source command `session`.

## Command Template

The user wants to manage their Codex session — name it, resume it later, or branch into parallel workstreams.

## Session Naming

Name the current session so it can be resumed by name later:
```
/rename <feature-slug>
```
Example: `/rename auth-refactor-2026` or `/rename bug-payment-timeout`

Good names: feature slug, bug short-name, date if needed. Lowercase kebab-case.

## Resuming Sessions

```bash
# Resume the most recent session
Codex --continue

# Resume a specific named session
Codex --resume auth-refactor-2026
```

Use `--continue` at day-start when you finished cleanly yesterday. Use `--resume <name>` when you have multiple named sessions (parallel workstreams).

## Side Questions (no history bleed)

Ask a question without polluting the conversation context:
```
/btw <question>
```
The question and answer never appear in conversation history. Good for quick lookups: `/btw what's the Pydantic v2 syntax for discriminated unions?`

## Session Branching Pattern (multi-session feature work)

Use this when a feature will span multiple work sessions:

1. **Start of feature:** `/rename <feature-slug>` — give the session a stable name
2. **End of each session:** run `/persist` — saves state to SESSION.md + memory files  
3. **Next session start:** `Codex --resume <feature-slug>` + read SESSION.md to re-orient
4. **Parallel workstreams:** name each session distinctly (`bug-payment-timeout`, `feature-new-dashboard`) — they stay isolated

## Key Distinction

Session naming (`/rename`) is for human orientation and easy resume. SESSION.md + memory files are the actual state preservation mechanism. Always run `/persist` before ending a session — the name alone doesn't save your work.

## When to Use Named Sessions

- Feature work spanning multiple days
- Two bugs being debugged simultaneously (keep contexts separate)
- Any session where you'll want to return to exactly this context tomorrow
- Handoff scenarios: name it, `/persist`, then `Codex --resume` from a different machine after vault sync
