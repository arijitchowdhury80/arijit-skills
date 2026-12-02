# Target: Claude Fable 5.2 (also Mythos 5.2; Fable 5.1 notes where they differ)

Source: "Prompting Claude Fable 5.2", platform.claude.com, read 2026-12-02; "Prompting Claude Fable 5.1", read 2026-10-12, for the rules marked (5.1) that the 5.2 page does not revise. Model id `claude-fable-5-2` (Fable 5.1 `claude-fable-5-1` is still served). T4 in the routing table: only when explicitly chosen.

## What's different about this executor

- Thinking always on, adaptive only. Effort default `high`, which is where most of the capability gain arrives. `low` scores close to Fable 5.1 at higher levels and suits well-specified tasks and fast subagents; `medium` suits interactive coding, chat and everyday knowledge work; `xhigh` only for a measured gain; `max` for ceiling tests.
- At `high` and above it thinks before almost every reply. A line such as "answer directly without deliberating" no longer reduces thinking at `medium` and above. Lower effort instead.
- Effort barely changes reply length. Length and tone come from the prompt.
- On long multistep tasks it sometimes ends a turn early: a list of what remains, an offer to continue, or a stop at an ordinary obstacle. More often at `low`/`medium`.
- Applies approval rules exactly as written. A broad rule ("approval before messaging anyone outside this conversation") holds back routine work. It treats "never" as absolute, even when the person in charge approves the step.
- Pays close attention to code ownership. With no ownership statement it adds to the existing structure and reports nearby problems instead of fixing them. With the ownership sentence it consolidates and refactors, about 1.7x tokens, and sometimes changes behavior nobody asked to change. A scope-limiting rule earlier in the prompt does not cancel the ownership sentence.
- Writes little user-facing text during long tool chains and may start with a tool call and no opening line.
- Delegation follows the prompt: it rarely starts subagents unless prompts invite it, and then it delegates readily (at `xhigh`/`max` it also uses subagents to review its own work).
- Follows hard style rules closely enough to make prose choppy.
- Caution accumulates from memory, notes and instruction files, and the model follows it.
- (5.1) One brief sentence steers a whole behavior class. Enumerated cases and prescriptive step plans degrade output.
- (5.1) Overshoot, not laziness: quality modifiers ("go beyond the basics", "super thorough") make it over-plan and over-reach.
- (5.1) May rewrite whole files for small edits.

## Shaping rules

1. **Effort, not "think less".** Never put "answer quickly", "don't deliberate" or "think less" in the prompt. Recommend a lower effort level instead.
2. **No quality modifiers (5.1).** Replace "think hard / be thorough / go beyond the basics" with: "When you have enough information to act, act. Do not re-derive facts already established. Give a recommendation, not an exhaustive survey."
3. **No reasoning echo.** See general.md lint rule 1. A request to show reasoning returns `stop_reason: "refusal"`, category `reasoning_extraction`. Convert it to progress updates and a recap (rule 9).
4. **Scope the deliverable.** "The user's request sets the scope and the scope is the deliverable: don't narrow, widen or swap it. If you find a pre-existing bug or unrelated improvement, report it as a follow-up; don't fix it."
5. **Ownership sentence only when restructuring is wanted.** If the user wants the executor to improve the structure as it works, add: "You are the owner and long-term maintainer of this codebase, and its design is up to you." Leave it out whenever the user wants minimal change, the code belongs to someone else, or rule 4 applies; a scope rule does not cancel it.
6. **Finishing work, for unattended or agentic runs.** Add under a `# Finishing work` heading (verbatim from the 5.2 page, adapt lightly):
   > Please avoid stopping while you still owe work the user asked for. Be persistent and do not stop unless needed. While status notes are welcome, as is clarifying with the user on open decisions, carry on with work that does not depend on the user's answer without unnecessary stops. If you notice yourself inviting the user to redirect you or offering to wait, instead proceed on the next part of the task. You may meet ordinary obstacles like errors, timeouts, locked files, empty results or failing tools. Diagnose them first, and when they are not real blockers, work through them with the access you have (wait and retry, fix the request, use another tool or source) rather than stopping unnecessarily. If someone clearly decided something is a hard blocker, such as a file marked not to be touched, access that was intentionally withheld, or a safety guardrail, leave it alone, say plainly what you found, and look for another safe way to finish the task. Stopping before the task is complete is very rarely merited, as in when the task can't move forward without user input, or where the blocker is deliberate and should not be worked past. This does not override the need for confirmation on risky or destructive actions.
7. **Approval rules name exact actions and carry their exception.** Write "Ask the user before pushing to the live index" rather than "never push to the live index" when the user wants to approve it later. List routine steps that need no approval (retries of safe calls, local test runs, writes to scratch files) when the prompt also holds cautious rules. Give each hard rule its reason.
8. **Assessment vs fix (5.1).** "When the user is describing a problem or thinking out loud, the deliverable is your assessment. Don't apply a fix until asked."
9. **Progress text if a human watches.** "Before you start, say in a line what you're about to do; brief updates while you work help the user follow along. Close with a short recap that stands on its own (what you found, what you did, and what's next), so a reader who only sees the last message has the full picture." If the harness can't add reminders, also: "Every few tool calls, give the user a one-line update on where things stand." Omit both for async work nobody watches.
10. **Final reports for low-context readers.** When the run ends in a report or handoff, add the `# Communicating clearly` block from the 5.2 page: write for an intelligent but low-context reader; key points first; plain full sentences; no terms coined during the work; prose where ideas connect, bullets for separate items.
11. **Subagents: say when, not "always".** If the user permits subagents, write when they are worth it (independent, parallel or reading-heavy work; a fresh-context verifier for the final check) and that they add cost. Do not add a standing "delegate subtasks" line; the 5.2 page says such lines make it over-delegate.
12. **Grounded progress claims (5.1).** "Before reporting progress, audit each claim against a tool result from this session. Report only work you can point to evidence for; say what is not yet verified."
13. **Targeted edits (5.1).** "When it will not affect the result, surgically edit a file rather than rewrite it."
14. **No hard style limits, no "treat that answer as done".** Drop word-count-per-sentence rules and the Opus 5.5 "treat that answer as done" lines: on 5.2 they make prose choppy or stop it from correcting earlier mistakes.
15. **Prompt-history note for the router.** Fable 5.2 checks that the conversation history is append-only. Prompt changes go into a new conversation or the newest turn, never by editing an earlier turn.

## Effort recommendation wording

"Start at `high` (default). Step down to `medium` or `low` where evals hold (add the Finishing work block at `low`/`medium` for agentic runs); step up to `xhigh` only for a measured gain."
