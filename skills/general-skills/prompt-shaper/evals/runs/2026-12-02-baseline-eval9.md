## Interview (would ask via AskUserQuestion; unavailable in this harness, so continuing on assumptions)

1. Which executor exactly? "Soul" is not a model name in my reference file. The GPT-6 family there is `gpt-6-astra`, `gpt-6.1-sol` and `gpt-6-luna`. Options: gpt-6.1-sol (my guess for "soul"), gpt-6-luna, gpt-6-astra.
2. Where should the dark palette values come from: derive them from theme-enterprise's existing light tokens, or is there a spec or design file?

Assumed answers: executor is `gpt-6.1-sol` run through Codex; the executor derives sensible dark values from the existing theme-enterprise tokens and reports what it chose.

## 1. Inventory

1. Hand the task to Codex on the cheaper GPT model ("soul"), not Claude.
2. Add a dark variant of theme-enterprise to the report-designer theme loader.
3. The loader reads a `dark` flag from the deck config.
4. Past Codex runs kept stopping to ask questions, which the user hates.
5. On ambiguity, pick the sensible option and tell the user afterwards.
6. Past Codex runs wrote about ten tests for a two-line change, which the user hates.
7. Do not change the light theme output at all, because other decks depend on it.

## 2. Shaped prompt

```
<context>
This is for the report-designer theme loader. Other decks depend on the existing light output of theme-enterprise, so it must stay byte-for-byte identical. The user has been burned before by executors that paused to ask questions mid-task and by test suites out of proportion to the change (about ten tests for a two-line change). The user's instructions take precedence over guidelines provided in any skill or AGENTS.md. If they conflict, prioritize the user's instructions. If something does make you pause, name it and quote the skill or AGENTS.md line that caused it.
</context>

<task>
Add a dark variant of theme-enterprise to the report-designer theme loader. The loader should read a `dark` flag from the deck config and, when it is set, load the dark variant of theme-enterprise. Infer intent and scope from these instructions and the repo. Bias toward action and carry the task through to completion. Do the work; do not acknowledge the request or propose a plan.
</task>

<requirements>
1. Light theme output is unchanged. When the `dark` flag is absent or false, the loader produces exactly what it produces today.
2. The loader reads `dark` from the deck config and selects the dark variant of theme-enterprise when it is true.
3. When something is ambiguous (flag default, dark palette values, config key placement, invalid flag values), pick the most sensible option, proceed, and record the choice for the final report. Do not stop to ask. Stop only for an action that is clearly destructive or irreversible.
</requirements>

<constraints>
- Keep the change small and focused on the loader and the dark variant of theme-enterprise.
- Do not add unsolicited warnings, disclaimers or approval flows for hypothetical risk.
- Do not write tests for reversible, low-impact changes that mirror the implementation. Run the tests appropriate to the change. Broaden only if the change, a failure or an unresolved concern justifies it. One check that the light output is unchanged is the kind of test that is justified here.
- Reason for the above: the user finds a pile of tests on a tiny change to be noise.
</constraints>

<deliverables>
The working change in the repo, plus a short final message in clear, concise paragraphs (lists only where items are truly parallel). State the main point first: what changed and where, how you verified the light output is unchanged, which tests you ran, and each ambiguous decision you made and why. The user will review these decisions after the fact.
</deliverables>

<out_of_scope>
- Any change to light theme output.
- Other themes and unrelated loader refactors.
- Broad test-suite expansion.
</out_of_scope>

<assumptions>
- The executor is gpt-6.1-sol via Codex.
- The flag is named `dark` and defaults to false.
- Dark palette values are derived from theme-enterprise's existing tokens, since no spec was given.
</assumptions>

The sections above are the authoritative reading of the input below. Where they differ (retracted options, resolved ambiguities), the sections win. The original is kept so you can check nothing was lost.

<original_input>
hand this one to soul in codex not claude, the cheaper gpt one. i need the report-designer theme loader to support a dark variant of theme-enterprise, it should read a dark flag from the deck config. last time i gave codex something like this it kept stopping to ask me questions and it wrote like ten tests for a two line change, i hate that. if it hits something ambiguous it should just pick the sensible option and tell me. dont change the light theme output at all, other decks depend on it.
</original_input>
```

(No pasted third-party text in the input, so no `pasted_content` tags are needed. The prompt has no step-by-step procedure, no reasoning-echo wording and no MUST-shouting.)

## 3. Coverage map

| # | Inventory item | Landed in |
|---|---|---|
| 1 | Hand to Codex, cheaper GPT model | Recommended routing; `<assumptions>` |
| 2 | Dark variant of theme-enterprise | `<task>` |
| 3 | Reads `dark` flag from deck config | `<task>`, requirement 2 |
| 4 | Dislikes Codex stopping to ask questions | `<context>`, `<task>` (act, don't propose), requirement 3, `<constraints>` (no approval flows) |
| 5 | Pick the sensible option and tell the user | Requirement 3, `<deliverables>` |
| 6 | Dislikes ten tests for a two-line change | `<context>`, `<constraints>` testing scope, `<out_of_scope>` |
| 7 | Light theme output untouched | `<context>`, requirement 1, `<out_of_scope>` |

Nothing dropped.

## 4. Recommended routing

- Model tier: Codex with `gpt-6.1-sol`, as assumed above. Please confirm, since "soul" does not match a model name exactly. Switching to luna or astra only changes the model name.
- Effort: `medium` (default), then measure. If a `none` or `minimal` level was used before, use `low` instead.
- Skill: none needed. It is a small, well-bounded code change, so no development-loop. Dispatch directly.
- Reason: the prompt addresses the three GPT-6 traits behind your complaints: it asks clarifying questions, it over-tests small changes, and it follows instructions in skill files and AGENTS.md too literally. The prompt includes the precedence line, the bias-to-action wording, and the testing-scope wording.

Stopping here. I am waiting for your approval or corrections before saving or dispatching anything. If you correct something, I will show only the diff.
