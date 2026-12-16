---
name: checkpoint
description: Persist project work locally, into the Obsidian wiki and project tracker, and to an existing Git remote; verify results and optionally resume in a fresh task. Use when the user says checkpoint, checkpoint this, or save our progress. Not for database or model-training checkpoints.
---

# Checkpoint

A checkpoint preserves task state, knowledge, decisions, documentation, task tracking and relevant Git work. The user has authorized these stages on invocation. Saving alone does not clear context or create a new task. This is an agent-operated workflow with verification helpers, not an installed background hook.

## Fixed production destinations

- Project root: `~/Dropbox/AI-Development`
- Vault: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain`
- Portfolio tracker: `~/Dropbox/AI-Development/Obsidian/Arijit-Second-Brain/Projects/AI-OS/My-Projects.md`
- Record Knowledge: `~/.agents/skills/record-knowledge/SKILL.md`
- Project Tracker: `~/.agents/skills/project-tracker/SKILL.md`

Use the actual active workspace under the project root. Resolve the project slug from its saved checkpoint and vault index; record that mapping explicitly. Do not guess a Google Drive fallback or invent a second vault. Missing canonical storage is a failed stage, not permission to skip it. For explicitly isolated evaluations only, use the supplied fixture workspace/vault/tracker roots and never touch production destinations.

## Execute

1. **Inventory and journal.** Read project instructions, session, task plan and relevant source artifacts. Identify all touched projects, exact vault destinations and Git roots/remotes. Use a unique run ID and retain the run receipt under the project's existing checkpoint/evaluation area, or `.checkpoint/runs/<run-id>/`. Record the run start, source task ID if available and scope. Read [verification.md](references/verification.md) and snapshot append-only logs, immutable sources and files to be changed before writing. For concurrent tasks, use task-specific session files and refresh shared files before narrow edits; do not overwrite another task's state.
2. **Save local state.** Reconcile latest user corrections with actual outputs. Update the living plan, completed/remaining work, decisions with reasons, failures, open questions, tests and exact next action. Update SESSION.md (or task-specific checkpoint), beginning with YAML updated/status/active_problem/summary/next_action/plan/vault_project fields. Keep relevant prior facts; distinguish attempted from verified work. Check AGENTS.md and correct entry-point pointers if stale, preserving unrelated rules. Archive completed problem outcomes in existing knowledge files.
3. **Persist knowledge and portfolio.** Apply [vault-and-tracker.md](references/vault-and-tracker.md), invoking the two named skills by reading and following their current procedures. The user's checkpoint request supplies authorization; do not repeat optional capture/interview confirmations when context already establishes the project. Update the project wiki, relevant source/concept/entity/synthesis pages, ADRs, task ledger, project log, portfolio tracker and local tracker status pointer. Preserve distinctions between reported claims and independently tested findings.
4. **Clean and check.** Inspect changed files for malformed frontmatter, broken local links, orphaned new notes, conflicting status, duplicate current truth and stale pointers. Fix these within the checkpoint scope. Clean only agent-created scratch outputs known to be disposable; list anything uncertain. Never delete raw evidence, append-only history, unrelated user work or run broad git clean/reset. Do not expand into a vault-wide rewrite. Read back the saved results and run appropriate existing validators.
5. **Git persistence.** Apply [git.md](references/git.md). Commit and push relevant reviewed files to the existing project remote, without another routine permission prompt. Capture commit and remote verification. Handle each touched Git root separately, including the vault only when it has its own configured remote. No repository or remote means `not_applicable` with discovery evidence, not a fabricated push. Never create a repo/remote or publish a new destination implicitly. Preserve a durable partial receipt if upload fails and resume without duplicate commits.
6. **Finish shared status.** Record the Git outcome/commit in the tracker and session log. Refresh existing configured graph/dashboard tools after synthesis, and queue configured asynchronous sync using its existing contract. Discover and inspect commands before executing them; do not invent a queue format. If infrastructure is absent, mark not applicable; if present but failing, record partial completion. Avoid circular commits of receipts that include their own commit hash: receipt is operational evidence outside its own committed scope; identify any post-commit status files and persist them in a separate appropriate docs commit if their Git root is configured.
7. **Verify and report.** If nothing changed since the last verified checkpoint, revalidate saved state and remote status, report unchanged stages, and avoid duplicate knowledge/log entries or commits.  Produce a receipt using the required stages and evidence contract. Run the bundled `verify.py` over that receipt and the before-snapshot. This checks files and preservation, not the truth of every statement. Perform a semantic read-back too: a fresh reader must recover goal, constraints, decisions, completed work, blockers and next step from the checkpoint/plan/evidence. Report every stage as pass, unchanged-with-evidence, not applicable, or failed. Required failures mean **partial checkpoint**, even if local save succeeded. Fix recoverable errors; don't repeat a failed network push indefinitely. After a successful explicit checkpoint, ask once: “Want a new session?” If the user already supplied yes/no, honor it. Milestone autosaves need not interrupt ongoing work.

## Resume or fresh session

Read [handoff.md](references/handoff.md) only when resuming or when the user answers yes to a new session. No keeps the current task and continues the authorized work; checkpoint remains saved. Yes authorizes creating a new task in the SAME local project, reading saved state and reporting the recovered position. Do not claim to clear the old context or erase its history. Do not create/fork/archive tasks merely to test the skill without user authorization; use an isolated fresh evaluator for recovery testing.

## Scope

Native Codex memories are generated state; do not edit them as a substitute for project records. No new timed automation, deployments, PR merges, external messages, installs or destructive cleanup are implied. A checkpoint's Git push may trigger existing repository automation; inspect the destination and applicable repository instructions. The user's explicit checkpoint authorization supersedes older skill text that offers to ask again before ordinary recording or committing. Unknown destination, sensitive file content or conflicting changes require resolving the concrete issue, not guessing.
