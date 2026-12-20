---
name: run
description: Use when asked to run agent-workflow, coordinate an Implementer and independent Reviewer on one engineering task, or resume their recorded handoffs.
compatibility: Existing workspace, Git, separate sessions, Unix and Python 3.10+ with PyYAML (or uv).
---

# One task, three roles

Read the [review protocol](protocol.md) and the instructions for your role:

- [Coordinator](roles/coordinator.md) — main conversation, approvals, dispatch and delivery.
- [Implementer](roles/implementer.md) — technical proposal, code and fixes.
- [Reviewer](roles/reviewer.md) — independent contract and implementation decisions.

## Execution context

Use the existing workspace, assigned Git checkouts and one shared task directory.
Apply relevant project instructions, permissions and evaluation criteria.
If a required input is missing, report it to the Coordinator.
Leave workspace provisioning and configuration to setup.

For status only, read the latest records without writing or dispatching.
