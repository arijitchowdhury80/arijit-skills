# Git persistence

User checkpoint authorization includes an ordinary scoped commit and push to an existing configured project remote. It does not authorize creating a public repository, changing remotes, force pushing, deploying explicitly, or merging a PR.

Inspect git status, branch, upstream, remote destination and relevant diff before mutating. Preserve unrelated staged/unstaged files. Review an explicit list of task-owned files for credentials, private source recordings, accidental binary/output bulk and unrelated changes. Do not print credentials or stage all files indiscriminately. If one file mixes unrelated work, resolve ownership before staging it.

Use `scripts/git_checkpoint.py --help` for the exact CLI. Supply a JSON allowlist of relative file paths, a commit message, and a receipt path outside the commit scope. Read the script receipt even when exit is nonzero. Use a local bare remote only in an isolated evaluation, never claim that test proves GitHub account authorization.

No repo/no remote => not applicable with evidence. A configured inaccessible remote, rejected push or verification mismatch => failed/partial, retaining local saved work and commit ID. Preexisting unpushed unrelated commits must not be silently uploaded. Do not reset/rebase/stash/force push as recovery. Prefer the same receipt for retry after fixing a transient issue; do not create duplicate commits. If safe integration requires a decision, report the concrete blocker.

After push, verify the remote branch points to the intended commit, and confirm the intended files were included. Record excluded files and remaining dirty work explicitly. Updating a GitHub-backed project means committed files and verified remote branch here; issues, PR descriptions or GitHub Projects are updated only if already part of the active task and authorized.
