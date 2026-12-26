# Workspace instructions

Use the `agent-workflow` plugin for this workspace.

- For configuration, knowledge, review criteria, support resources, refresh and repair, use `agent-workflow-setup` (Claude Code: `/agent-workflow:setup`).
- For development, review, handoffs and task status, use `agent-workflow-run` (Claude Code: `/agent-workflow:run`).
- For publishing reviewed changes, CI and merging, use `agent-workflow-land` (Claude Code: `/agent-workflow:land`).
- For tracked resource cleanup, use `agent-workflow-cleanup` (Claude Code: `/agent-workflow:cleanup`).

Read `permissions.md` and the applicable repository instructions.
Use the workspace's `knowledge/` and `evaluation/` documents for project context and review criteria.
Keep task records in `.agent-workspace/job-records/`.

When the user gives a clear ongoing project rule during development, save it through the current workflow.
After each update to `knowledge/`, `evaluation/` or `support/`, briefly tell the user what changed and where.
Keep one-time requests local and confirm permission changes.

If a required skill is unavailable, tell the user which skill must be installed.
