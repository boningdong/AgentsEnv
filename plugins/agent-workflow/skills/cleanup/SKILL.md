---
name: cleanup
description: Reclaim tracked agent-workflow worktrees, build outputs and Docker resources after verified merge or an explicit cleanup request, including abandoned tasks and shared batches.
---

# Clean up a task or batch

Act as the [shared Coordinator](../../shared/coordinator.md).
Resolve links from this skill's real directory.
Proceed only after verifying every intended PR merged and `uv run /path/to/shared/records.py TASK landing merged` passes, or on an explicit cleanup request.
Respect project permissions, user data and active sessions.
Local review alone never triggers cleanup.
Status requests are read-only.

## Establish ownership

Read [resources.yml and its references](../../shared/records.md) from the resolved task directory.
Check active sessions, pending engineering or landing work, user testing and live consumers.
Update usage and batch membership in the owning manifest before deciding what to remove.
Retain resources with uncertain identity, unexpected contents, missing ownership proof, ongoing use or incomplete batch membership.
Never infer ownership from names alone or reconstruct a missing manifest by scanning the machine.
Preserve task records, evidence, primary checkouts, branches, shared caches and existing user resources.

## Reclaim in order

Work from a stable directory outside the resources.
For each entry skip `removed` and `absent`.
Confirm the exact recorded location and current owner, recheck permissions, and run
`uv run /path/to/cleanup/scripts/check.py TASK KEY` on the owning manifest immediately before removal.
This helper checks identity and selected usage signals; the Coordinator verifies exclusive ownership and safe contents.
On failure retain the resource unless authoritative inspection confirms it is already absent.
An inaccessible Docker daemon or permission error cannot prove absence.

1. **Containers:** verify the active Docker context matches `location`, inspect mounts and workload, and confirm no consumers.
   Stop only the matching task container and remove it by full ID without deleting volumes.
2. **Images:** verify context, tags and references, then remove only the unused, exclusively owned image by full ID.
3. **Build outputs:** inspect the exact recorded path for user files, tracked files, nested repositories, mounts and links.
   Remove only verified disposable outputs inside the assigned build boundary.
   Never use broad clean commands, globs or global pruning.
4. **Worktrees:** retain any checkout with pending use, unmerged or unpreserved work, local changes, unknown ignored files or retained resources inside it.
   If a workflow-created `.agent-workspace` symlink is the only extra entry, verify its provenance and exact target before unlinking only that link and repeating the check.
   From the owning primary checkout use `git worktree remove PATH` without force.
   Never remove the primary checkout, a branch or the task directory.

Before acting, save the attempt time and intended operation.
After each operation verify the result and save `status` (`removed`, `absent`, `retained` or `failed`), `attempt` and `reason` immediately.
On interruption reconcile actual state before retrying.
Continue independent safe work after a failure and retain dependent resources.
Report `cleaned` only when all applicable entries including references are removed or confirmed absent.
Otherwise list retained resources, reasons and retry conditions separately from merge status.
