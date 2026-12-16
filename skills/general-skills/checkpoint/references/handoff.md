# Resume and optional fresh task

No: stay here. Do not compact or create a task. Continue the authorized objective, or stop if the request was only to checkpoint.

Yes: first ensure a durable checkpoint exists. If it is partial, disclose failed external stages and preserve their retry instructions; a user may still explicitly choose to hand off with that status. Use list_projects and match the actual workspace. Create a new task with create_thread and environment type local to use the saved project directly; no new worktree which could omit saved uncommitted files. Keep model defaults unless the user specifies otherwise. If no project matches, supply a manual same-folder resume prompt instead of guessing.

Prompt the new task with absolute paths to project AGENTS.md, task checkpoint and plan. Instruct it to read frontmatter and body, the active plan, vault index and only needed evidence. It must report objective, accepted constraints, verified completed work, unresolved blockers and exact next step. Stop after orientation unless the user also requested execution. Don't read the entire old conversation by default; use history for unresolved ambiguities only.

Creation returns a real threadId or setup clientThreadId. Don't use clientThreadId with tools requiring threadId. Wait for orientation when a real threadId is available, check the returned account against checkpoint facts, and report recovery gaps honestly. Emit the required created-thread directive. Open the new task if available and appropriate. Leave the old task intact unless asked to archive. Never call this a clear-context operation; a fork that copies history is not fresh context.

On any resume, prioritize latest user instructions and current artifacts over stale checkpoint assertions. Correct the checkpoint if evidence changed, then continue within scope.
