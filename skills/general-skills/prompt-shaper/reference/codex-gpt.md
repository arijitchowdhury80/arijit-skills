# Target: Codex / GPT-6.x family (Astra, Sol, Terra, Luna)

Source: OpenAI "Latest model" guide for GPT-6.2 Astra and Sol (developers.openai.com/api/docs/guides/latest-model, read 2026-12-02); OpenAI models page (learn.chatgpt.com/docs/models, read 2026-12-02); "Using GPT-6" prompting guide (read 2026-10-12) for rules marked (6.0) that the 6.2 guide does not revise. For the full OpenAI guide load the `codex:gpt-5-4-prompting` skill if installed; this file holds only the deltas that change how a prompt is shaped.

## Pick the model

| Model | Use for | Notes |
|---|---|---|
| `gpt-6.2-astra` | The most demanding work: cross-service bugs, hard research, long agentic runs | Highest cost of the family |
| `gpt-6.2-sol` | Everyday coding, writing, multi-source synthesis at lower cost | Default GPT dispatch target |
| `gpt-6.1-terra` | Fast, efficient writing, visual understanding (charts, screenshots) and computer use | No 6.2 Terra yet; the 6.2 guide does not cover it, so apply the 6.2 rules and check results |
| `gpt-6-luna` | Focused high-volume work: summarize, extract, narrow coding with a known good result | OpenAI's page says start it at a high effort level |

Older ids (`gpt-6-astra`, `gpt-6.1-sol`, `gpt-6-sol`) still run, but route new work to the rows above.

## What's different about this executor (6.2)

- More concise and direct by default than GPT-6 Astra. Existing "be concise" lines may now over-shorten answers.
- Without guidance it may propose a next step and wait for confirmation, or ask a clarifying question it could have answered by assuming.
- Writes fewer new tests than 6.0 when told to skip them; 6.0 over-tested small changes.
- Strong instruction following; conflicting guidance in skill files or `AGENTS.md` can make it pause (6.0).
- May delegate to subagents less than you want (6.0).
- Reasoning effort `low`/`medium`/`high`/`xhigh`/`max`; start new integrations at `medium`; move `none`/`minimal` to `low`. `temperature` and `top_p` are not supported. Tool calling needs the Responses API, and editing earlier history drops reasoning items.

## Shaping rules

1. **Precedence line (6.0).** "The user's instructions take precedence over guidelines provided in a skill. If they conflict, prioritize the user's instructions."
2. **Reversible assumptions, not questions.** "Make reasonable, reversible assumptions to carry work forward and state them if it progresses the task within scope. Only stop to clarify with the user if there is a significant change in task scope, you are concretely blocked, a decision only the user can make, or before an irreversible or destructive action."
3. **Persist to done.** "Bias towards action, and persist until you've completed the task the user asked for. Before finishing, check that every part of the request is covered and verified." Instead of ending on a suggested next step, it takes in-scope steps itself and flags its assumptions.
4. **Tests.** "Skip new tests unless requested, required by the repo, or needed to catch a specific regression."
5. **Coding style.** "Reuse existing logic in the user's repo when you can. Prefer readable code with clear names; do not use fewer lines, shorter names or dense one-liners as substitutes for simplicity. Avoid unnecessary indirection and abstraction." Name which existing callers' behavior must be preserved.
6. **Writing.** "Write using terminology the user and sources use. Use active voice and put the key points first." When editing someone's text, preserve their wording and meaning. Drop "be concise" lines carried from older prompts unless answers are still too long.
7. **Self-contained final answer.** "Treat your final answer as the user's first look at your work, and not as a continuation of intermediate commentary. Do not carry over working shorthand, jargon or abbreviations from your reasoning or tool calls."
8. **Delegation (6.0).** "If you can parallelize work by delegating to another agent, do so when it could save time or improve quality. Messages to other agents and your final answer may be read by a human; keep them legible."
9. **Frontend work.** Name the imagery and typography wanted; realistic images by default, SVG only on request; no decorative numbering, filler badges or redundant headings.

## Effort recommendation wording

"Start at `medium` (default for new work); `low` where you used `none`/`minimal`; raise it for complex or long-running tasks so the model persists through final checks. Measure before going higher."
