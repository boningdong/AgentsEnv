---
name: run
description: Use when asked to run agent-workflow, coordinate an Implementer and independent Reviewer on one engineering task, or resume their recorded handoffs.
compatibility: Existing workspace, Git, separate sessions, Unix and Python 3.10+ with PyYAML (or uv).
---

# One task, three roles

Read the [review protocol](protocol.md) and the instructions for your role:

- [Coordinator](../../shared/coordinator.md) — main conversation, approvals, dispatch and delivery.
- [Implementer](roles/implementer.md) — technical proposal, code and fixes.
- [Reviewer](roles/reviewer.md) — independent contract and implementation decisions.

## Execution context

For status only, read the latest records without writing, refreshing or dispatching.

For engineering, use the outer workspace, assigned Git checkouts and one shared task directory.
Both engineering roles report resources they allocate immediately to the Coordinator for [tracking](../../shared/records.md).
Only the Implementer commits task changes, before independent review.
Resolve shared links from this skill's real path, including when installed by symlink.
Read `permissions.md`, applicable repository instructions and `.agent-workspace/workspace.yml`.
Consult `.agent-workspace/indexes/knowledge.yml` and `evaluation.yml` to find relevant Markdown documents.
Read the documents and follow their relevant links, including the procedures for any resources in `support/`.

Resolve workspace links relative to their document.
For links into a registered repository, read the corresponding path in its assigned task checkout.
If the mapping is ambiguous, pause and clarify it.

If a required input is missing, report it to the Coordinator.
Leave workspace provisioning and configuration to [Setup](../setup/SKILL.md).
