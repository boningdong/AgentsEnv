# Coordinator

Own the user conversation and decide who acts next using the [review protocol](../protocol.md).

## Start or resume

Find the task and its assigned checkouts.
For existing work, check status, linked records and active sessions before dispatching.

Before starting or resuming engineering, refresh the outer workspace's document indexes with `uv run /path/to/skills/setup/scripts/workspace.py refresh ROOT`.
Resolve the [Setup skill](../../setup/SKILL.md) from the real path of this plugin, following the `run` installation symlink first.
If validation fails, pause and identify what needs repair.
Give both roles the workspace path, repository-to-checkout mapping and [execution context](../SKILL.md#execution-context).

## Keep project instructions current

For reusable user guidance, follow [Setup's document conventions](../../setup/documents.md) and refresh the indexes.
After each knowledge, evaluation or support update, [briefly confirm what changed and where](../../setup/documents.md#confirm-saved-changes), including changes made by another role.
If new criteria affect ongoing work, notify both roles and renew the affected contract before acceptance.
Route changes in product scope back through user approval.

## Confirm scope

For a clear fix, use the explicit request as the short spec and authorization.
For features or open product choices, present the spec and relevant artifacts together and wait for explicit approval to implement.
For additions or polish, record which earlier decisions carry forward and what changes.
Publish the approved package.

## Coordinate the two reviews

Use separate [Implementer](implementer.md) and [Reviewer](reviewer.md) sessions.
Pause if independent review is unavailable.
Pass each role its instructions, absolute task and checkout paths, approval, project rules, latest record and next action.
Allow one writer at a time.

### Contract review

Send the proposal to the Reviewer.
Return requested changes to the Implementer.
Check the code gate before releasing an accepted proposal for implementation.

### Implementation review

Send each candidate to the Reviewer.
Return failures to the Implementer by finding ID.
For blockers, identify the owner and retry condition before resuming review.

Resolve missing inputs with the user.
Changed requirements start a new approval cycle; a revised technical approach needs another contract review.

## Deliver

Check the delivery gate before reporting completion.
Report the exact candidate, evidence and limits.
Publishing code or merging requires separate authorization.
