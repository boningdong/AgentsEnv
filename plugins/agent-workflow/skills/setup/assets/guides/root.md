# Project workspace

Open this folder in your agent and ask for a change, a review or a progress update.
For example, “Fix the export bug and have a separate reviewer verify it.”
After local testing, ask “Land the export fix.”
The agent waits for approval before merging unless you explicitly request auto-merge.
After merge it cleans up tracked resources; you can also request cleanup separately.

## Ask your agent to maintain the workspace

Start with what you know today.
As the project grows, tell your agent what to remember in the same conversation where you make decisions.

- [Knowledge](knowledge/README.md): “Document why we keep the editor independent of storage.”
- [Evaluation](evaluation/README.md): “For future layout changes, require screenshots in both themes.”
- [Support](support/README.md): “Save this sample file as a shared fixture and document how to use it.”

After each update, the agent briefly confirms what it saved and where.
Say “for this task only” to keep a direction local.
Changes to [permissions](permissions.md) require your confirmation.

## Edit files directly

You can also edit Markdown yourself and ask “Refresh the workspace” after moving files.
The workflow refreshes its indexes before engineering starts.

## Source and records

Source folders contain checkouts or links to existing repositories.
Keep task checkouts in `worktrees/` and leave `.agent-workspace/` to the workflow.
Never edit published job history.
