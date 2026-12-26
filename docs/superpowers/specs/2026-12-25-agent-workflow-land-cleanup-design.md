# Landing reviewed changes and reclaiming resources

## Intent and approaches

Let users test reviewed changes locally for as long as needed, automate PR work on request, and recover disk space without losing work.
Keep `run`, `land`, and `cleanup` independently invocable within `agent-workflow`.
The Coordinator owns transitions and the durable records in `.agent-workspace/job-records/<task-id>/` outside disposable checkouts.

We chose optional `land` over asking every task to select a delivery stage.
This keeps local testing available and limits the mode choice to who authorizes merging.
Automatic cleanup alone misses abandoned work; explicit cleanup alone requires remembering to call it.
The chosen hybrid runs cleanup after confirmed merge and also accepts an explicit cleanup request.
Deployment, release management, branch deletion and global cache pruning are out of scope.

## Run and land

`run` stops after the existing delivery gate unless the user requested landing, including in the initial task request.
For a standalone `land`, locate the reviewed task and verify its delivery gate before publishing.
Pause for missing review, ambiguous targets or insufficient permissions.
Record the request, merge mode, repository, target, branch, reviewed candidate, commit, PR, outstanding feedback, latest checks, approval and merge result in `TASK/landing.yml` as they become known.
On resume reconcile with the remote before repeating any action.

1. The Coordinator pushes only the reviewed task commits and opens or reuses the matching PR.
   When a commit is needed, confirm the scope first and have the Implementer commit only task changes.
   Because the fingerprint includes HEAD, require a fresh handoff, independent review and delivery validation for the committed candidate before pushing.
2. Monitor CI and PR reviews for the current commit.
   Send actionable failures and feedback through the existing Implementer and Reviewer loop, validate again and update the same PR.
   Extend the protocol and validator to allow a recorded follow-up after a passing review for commit preparation or landing fixes, invalidating delivery until the new candidate passes.
   Preserve earlier records, renew contract review for changed approaches and obtain user approval for scope changes.
   Pause with evidence and a resume condition for access issues, persistent infrastructure failures or repeated unsuccessful fixes.
3. `manual` (default) waits for explicit user approval of the ready PR and commit; `auto` requires explicit authorization upfront and skips that pause.
   Both require passing CI, required approvals, resolved blocking feedback and repository rules.
   Recheck the remote head and requirements immediately before merging and condition the merge on the verified commit.
   A changed head invalidates readiness and manual approval.
4. Verify the remote merge result for each intended PR before automatic cleanup.
   Preserve resources on interruption, closure without merge or partial success.
   Report merged PRs, outstanding work and cleanup results separately.

## Resource tracking and cleanup

The Coordinator maintains `TASK/resources.yml` from task start, including resources created by either engineering role.
Register allocations as they occur and before handing off, including during retries.
Record kind, stable identity and location, owning task or batch, consumers, creation time, ownership evidence, cleanup status, last attempt and reason for retention or failure.
Use a single owning manifest for shared batch resources with references from consuming tasks.
Record batch membership explicitly; defer shared cleanup until all members are finished and no consumer remains.
Keep mutable operational records separate from immutable review history and update them atomically.

On confirmed merge or explicit invocation, check current ownership, active users and permissions before each removal.
Explicit cleanup may reclaim abandoned resources but never implies permission to discard unmerged work.
Skip uncertain, pre-existing, shared or active resources and report why.

- Stop and remove only matching task-created Docker containers, then remove exclusively owned images by verified identity when unused.
- Remove only recorded disposable build outputs within verified boundaries.
- Remove workflow-created Git worktrees last, after checking for local changes, untracked or ignored user files, unpreserved commits and active sessions.
  Preserve primary checkouts, records and evidence.

Never force removal or prune globally.
Record each outcome, treat verified absence as already cleaned, and support retry after partial failures without repeating completed removals.

## Verification and implementation choices

Test local completion, both merge modes, review after commit, CI fixes, changed heads, blocked and resumed PRs, and partial merges.
Exercise cleanup with disposable Git worktrees and simulated Docker resources, including shared batches, changed ownership, user files, repeated cleanup and partial failure.
Verify existing review gates and history validation still work before and after cleanup.
Leave helper layout, provider commands and exact YAML schema to implementation, following existing plugin conventions and project permissions.
