# Agent Workflow

Describe a change once.
Three agents use your project’s standards to plan, build and independently verify it.
Each decision is recorded so you can inspect the evidence or resume later.

```text
┌─────────────┐   agreed scope   ┌─────────────┐
│ Coordinator │─────────────────►│ Implementer │
└───▲─────▲───┘                  └───┬─────▲───┘
    │     │                          │     │
 request  │ verdict       plan, code │     │ feedback
    │     │                          ▼     │
┌───┴───┐ │                      ┌─────────────┐
│  You  │ └──────────────────────│  Reviewer   │
└───────┘                        └─────────────┘
```

The Reviewer checks the plan before coding, then tests the result independently.
The Coordinator reports what passed, what’s blocked and where to find the evidence.
Pushing and merging require separate authorization.

## Get started

1. [Install both skills](reference.md#install), then ask “Set up agent-workflow for `~/Projects/Editor`.”
2. Confirm the proposed workspace, review criteria and permissions.
3. Open the workspace and ask “Fix the export bug.”

## Teach the agent as you work

Try “Keep this sample file for future export tests and document the expected output.”
The agent briefly confirms what it saved in `knowledge/`, `evaluation/` or `support/`.
Say “for this task only” to keep an instruction local.

[Workspace layout, commands and history](reference.md)
