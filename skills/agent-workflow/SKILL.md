---
name: agent-workflow
description: Set up or update a project workspace for multi-role development. Coordinate local or GitHub tickets, batches, handoffs, independent review and recovery. Use for agent-workflow setup or run requests and for status questions in an agent-workflow workspace.
compatibility: Local Git, Python 3.10+ and uv. Independent review needs separate agent sessions.
---

# Agent Workflow

Choose the stage from the request. Read only that stage and the references needed for the task.

| Request | Stage |
| --- | --- |
| Set up, inspect a new project, refresh settings or register tools | [Setup](instructions/setup/workflow.md) |
| Ask about tickets, start work, plan a batch, resume or review | [Run](instructions/run/workflow.md) |

Resolve `scripts/` from the folder containing this `SKILL.md`, even when installed through a symlink.
Pass the outer workspace path explicitly. Never treat the skill directory as the user's project.
For status questions, read existing records without starting work.
For reusable instructions during ongoing work, follow [incremental updates](instructions/workspace.md#incremental-updates).
