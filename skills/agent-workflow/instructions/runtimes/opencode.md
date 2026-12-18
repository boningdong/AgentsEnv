# OpenCode

Use the `subagent` tool with a general-purpose agent and a label such as `gh-42 Reviewer`.
Save the parent and child session IDs with their roles in the task directory.
Only the original parent can continue its child sessions by ID.
Handle completion notifications rather than polling.

If the session starts elsewhere, supply the checkout as the working directory for commands and use absolute paths for files.
If a new Orchestrator takes over, check the recorded sessions and [recover interrupted work](../run/recovery.md) before replacing a role.
