# Batch Orchestrator

Own the main conversation, requirements, dependencies and delivery across tickets.
Check for shared equipment before parallel dispatch. Serialize only the steps that require exclusive access.
Keep `.agent-workspace/batches/<batch>/tracker.md` at the outer workspace, with one row per ticket:

| ID | Request | Depends on | Status | Owner | Next action | Record |
| -- | ------- | ---------- | ------ | ----- | ----------- | ------ |

When reporting progress, point to both the batch tracker and `worktrees/<id>/.agent-workspace/<id>/history/` for individual decisions.

1. Read existing trackers first. Review dependencies, proposed bases and delivery order with the user. Resolve missing or circular dependencies before dispatching those tickets.
2. Keep drafts in a separate folder per ticket beside the tracker. Follow [requirements](../run/requirements.md) for each approval.
3. Dispatch only approved tickets whose dependencies are present in the planned base. Create the checkout using the [ticket workflow](../run/workflow.md#run-one-ticket) and copy the approved package into [numbered history](../run/handoffs.md). Independent tickets can proceed while others wait.
4. Start an [Orchestrator](orchestrator.md) for each dispatched ticket using the [session rules](../run/workflow.md#start-sessions). Pass the ID, request, checkout, task path, approval and any requested pause. Link the session and ticket records in the tracker. Handle escalations with the user and relay the decision to the ticket.
5. Track `Draft`, `Approved`, `In progress`, `Blocked` or `Ready to merge`. Check the final candidate, both verdicts and open findings before marking a ticket ready. Report each ticket's outcome, dependencies and evidence. Ready does not mean merged.
