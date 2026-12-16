# Checkpoint evidence contract

Use a private run directory (0700), since before-snapshots may contain project information. The verifier needs Python 3 and PyYAML, already used by the installed skill validator. If unavailable, report the dependency issue instead of claiming automated verification.

Before edits, write a JSON array of objects with absolute `path` and `mode`: `append` for event logs, `immutable` for raw sources, `update` for mutable state. Run:

    python3 ~/.codex/skills/checkpoint/scripts/verify.py snapshot --spec <spec.json> --out <before.json>

For a two-zone index or tracker whose current zone is rewritten, separately preserve and compare the exact timeline/progress-log suffix; the entire file cannot be append-only. Write the extracted before and after suffixes as evidence and check `after.startswith(before)`. Do not mistake YAML delimiters for the body divider. Preserve other project blocks in shared files and verify them too.

After work, write a receipt JSON with:
- run_id, started, finished, workspace, vault_project, source_task (when available).
- `artifacts`: list of {path: absolute, sha256: current hash, frontmatter: true/false, required_keys: optional list, word_limit: optional number}. Include changed notes, relevant logs, stage discovery/error evidence and Git helper receipt. Hash real bytes after final writes.
- `stages`: keys local, vault, tasks, tracker, memory, cleanup, git, recency, infrastructure. Each has status (`pass`, `unchanged`, `not_applicable`, `failed`), summary, evidence (absolute artifact paths), and reason when skipped/failed. No required stage may disappear. A stage can summarize substages, but any applicable substage failure makes it failed. `unchanged` requires matching a pre-edit snapshot; do not touch files merely to fake activity.
- `git_receipts`: absolute paths to helper receipts for every claimed successful repository push. Each must be a hashed artifact with status completed and matching commit/remote_commit.
- `required_paths`: absolute paths to the session, plan, entry points and required references.
- `semantic_review`: objective, constraints, decisions, completed, blockers, next_action. Values explain how the saved state supports resumption, with evidence references. Unknowns stay explicit.

Then run:

    python3 ~/.codex/skills/checkpoint/scripts/verify.py verify --receipt <receipt.json> --before <before.json> --out <verification.json>

Only git/recency/infrastructure can be not applicable, and they need discovery evidence. Missing vault or tracker is a required-stage failure, not an optional skip. A failed verification exits nonzero. Preserve the receipt and failed output while fixing the specific problem. Use the original before-snapshot throughout retries.

Inspect the actual Git helper result, not only its existence: commit/push status must agree with the overall receipt. Record each configured repository independently. No remote is not applicable; failed access is failure. Keep receipts outside their own committed file list to avoid self-reference.

## Evaluation acceptance

Test native happy-path saving and resume, append-only/immutable preservation, no-Git behavior, Git push success and rejection, unrelated staged work, stale/contradictory state and repeated invocation. Run a fresh evaluator with only saved artifacts and the skill to recover state. Score execution and recovery separately; packaging validation is not a behavioral eval. Test remotes must be local bare repositories. Explicit fixture vaults are permitted only for isolated tests, not production fallback paths.
