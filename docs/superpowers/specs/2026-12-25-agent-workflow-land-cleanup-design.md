# Landing reviewed changes and reclaiming resources

## Intent and approaches

Let users test reviewed changes locally for as long as needed, automate PR work on request, and recover disk space without losing work.
Keep `run`, `land`, and `cleanup` independently invocable within `agent-workflow`.
The Coordinator owns transitions and the durable records in `.agent-workspace/job-records/<task-id>/` outside disposable checkouts.
Move the Coordinator instructions into a shared role used by all three skills.
Keep the same user conversation, approval rules, role separation, single writer, and review responsibilities.
Invoking another skill does not start a second Coordinator.

Track `reviewed` for the current committed candidate and `merged` for its verified integration across all intended PRs.
Track `cleaned` separately when all disposable resources are reclaimed.
Explicit cleanup can finish without a merge, and incomplete cleanup never reverses a verified merge.

We chose optional `land` over asking every task to select a delivery stage.
This keeps local testing available and limits the mode choice to who authorizes merging.
Automatic cleanup alone misses abandoned work; explicit cleanup alone requires remembering to call it.
The chosen hybrid runs cleanup after confirmed merge and also accepts an explicit cleanup request.
Deployment, release management, branch deletion and global cache pruning are out of scope.

## Run and land

`run` owns all code edits and commits.
The Implementer commits all feature changes in one or more meaningful commits before independent implementation review, including on retries.
Require the reviewed HEADs and no outstanding feature changes at delivery.
Preserve unrelated changes and isolate the task or pause if ownership is unclear.
Keep earlier uncommitted reviews readable, but route them through `run` for committing and fresh review before landing.
`run` stops after delivery unless the user requested landing, including in the initial task request.
For a standalone `land`, locate the reviewed task and verify its delivery gate before publishing.
Pause for missing review, ambiguous targets or insufficient permissions.
Record the request, merge mode, repository, target, branch, reviewed candidate, commit, PR, outstanding feedback, latest checks, approval and merge result in `TASK/landing.yml` as they become known.
On resume reconcile with the remote before repeating any action.

1. `land` pushes only the verified reviewed commits and opens or reuses the matching PR.
   It never edits code or creates local commits.
   If the delivery contract fails, return control to the Coordinator before publishing.
2. Monitor CI and PR reviews for the current commit.
   The Coordinator routes code failures, uncommitted work and actionable review changes to `run`, then resumes `land` on the same PR after a fresh delivery check.
   Extend the protocol and validator to allow a recorded follow-up after a passing review, invalidating delivery until the new candidate passes.
   Preserve earlier records, renew contract review for changed approaches and obtain user approval for scope changes.
   Retry only transient CI failures within `land` on the same commit.
   Proposed default: allow two retries per distinct failure per task, configurable by project, including repeated fix attempts across commits.
   Persist counts across sessions and distinguish waiting for checks from retrying failures.
   Pause with evidence and a resume condition for access issues, unclear failures or exhausted retries.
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

Test unchanged Coordinator behavior, committed delivery, legacy handoffs, both merge modes, routing fixes to `run`, transient CI retries, exhausted limits across resumes, changed heads and partial merges.
Verify `land` never edits or commits and that cleanup status is independent of merge status.
Exercise cleanup with disposable Git worktrees and simulated Docker resources, including shared batches, changed ownership, user files, repeated cleanup and partial failure.
Verify existing review gates and history validation still work before and after cleanup.
Leave helper layout, provider commands and exact YAML schema to implementation, following existing plugin conventions and project permissions.
