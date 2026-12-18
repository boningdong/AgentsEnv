# Ticket handoffs

Keep working files under `<worktree>/.agent-workspace/<id>/`.
Use task-relative links for records and evidence.
Keep records out of product commits.

## Required templates

Use the skill's templates for new records. Keep YAML keys and role names exact, replace placeholders and quote text such as dates.
Write the reasoning in your own words. Project criteria come from the workspace and agreed task.

| Owner | Record |
| --- | --- |
| Orchestrator | [Product spec](../../assets/templates/product-spec.md) and [approval](../../assets/templates/approval.md) when required |
| Implementer | [Contract](../../assets/templates/contract.md) and [implementation handoff](../../assets/templates/implementation-handoff.yaml) |
| Reviewer | [Contract review](../../assets/templates/contract-review.md) and [implementation review](../../assets/templates/implementation-review.md) |
| Current owner | [Review state](../../assets/templates/review-state.yaml) |

## Publish

Use one increasing sequence in `history/` for all roles.
The current owner creates a new entry without replacing prior files.
Record the author, date, decision, exact entry answered, evidence and next owner or reason to wait.
Use the suffixes below even when numbering changes. Keep supporting material outside the numbered sequence.
Each required check has one stable ID. Both result lists cover those IDs exactly; discuss optional observations in the review text.
Use `addressed` and `open_blockers` for lists of finding IDs.

```text
001-product-approval/       # only when a spec is needed
002-contract-proposal.md
003-contract-review.md
004-implementation-handoff.yaml
005-implementation-review.md
```

For approval, retain the spec and all approved references and assets byte for byte.
In `approval.md` record the user's confirmation, working paths, copies and SHA-256 hashes.
Keep any additional human contract confirmation in `approvals/<proposal-sha256>.md` outside `history/`, tied to the exact accepted proposal.
For a candidate without a commit, keep a binary-capable diff from the base plus relevant untracked files and restoration steps, excluding task records.
Link evidence to the candidate tested.

After saving the entry, update `review-state.yaml`: keep the original request and base, set `stage`, `next_actor`, `next_action`, `latest_entry`, and any `wait_condition`, outstanding findings or verdicts.
Stages are `requirements`, `contract`, `implementation`, `implementation_review` and `complete`.
Only the numbered review establishes acceptance.

Notify the Orchestrator of the entry path and next owner. For interruptions or blockers, follow [recovery](recovery.md).

## Validate before advancing

The Orchestrator must validate each engineering exchange with `uv run /path/to/scripts/handoff.py TASK`, where `TASK` contains `history/`.
Use `--gate code` before initial implementation or a revised contract, and `--gate deliver` before reporting readiness.
The default check accepts properly recorded negative decisions. A valid record alone never authorizes progress.
On an error, pause and have the owner publish a corrected entry. Preserve earlier versions.
For legacy tickets, preserve old records and publish a fresh proposal and review under the new format before resuming engineering.

The script checks structure, links, proposal hash, check IDs and verdict consistency.
Agents verify the human approval, actual checkout contents, evidence, independence and applicability of project rules.
