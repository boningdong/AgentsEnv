# Engineering review protocol

Use the existing outer workspace's `.agent-workspace/job-records/<task-id>/` as `TASK`.
All checkouts for this task share it.
Resolve any existing task symlink before publishing.

## Publish a record

### Choose the template

| Author      | Template                      | What the next role needs                          |
| ----------- | ----------------------------- | ------------------------------------------------- |
| Coordinator | [Product approval][approval]  | Sign-off, scope and retained decisions            |
| Implementer | [Contract proposal][proposal] | Checkouts, base commits, criteria and checks      |
| Reviewer    | [Contract review][decision]   | Proposal SHA-256, decision and reasons            |
| Implementer | [Implementation][handoff]     | Changes, restoration steps, results and fixes     |
| Reviewer    | [Independent review][review]  | Candidate digest, evidence, verdicts and blockers |
| Coordinator | [Follow-up][follow]           | Reason to reopen a passing candidate             |

[approval]: assets/templates/product-approval.md
[proposal]: assets/templates/contract-proposal.md
[decision]: assets/templates/contract-review.md
[handoff]: assets/templates/implementation-handoff.md
[review]: assets/templates/implementation-review.md
[follow]: assets/templates/follow-up.md

### Prepare the draft

Each role copies its template into `TASK/drafts/`, fills in the Markdown and YAML, and publishes through [handoff.py](scripts/handoff.py).
Use your runtime session ID, or a unique label assigned by the Coordinator to an actual separate session if IDs are unavailable.

Set `after` to the latest number you read (0 initially).
On a stale draft, read the new decision before revising.

### Publish and verify

`KIND` is the template's filename without `.md`.

```sh
uv run /path/to/scripts/handoff.py TASK status
uv run /path/to/scripts/handoff.py TASK publish KIND DRAFT.md
uv run /path/to/scripts/handoff.py TASK validate --gate code
uv run /path/to/scripts/handoff.py TASK validate --gate deliver
```

The script locks the task directory, validates the exchange, assigns the next number and publishes atomically.
Return the published path to the Coordinator.

Never edit, delete or renumber published records.
Keep old evidence files available under unique names.

## Gates and retries

### Product approval

The Coordinator keeps `product-spec.md` beside the approval draft and lists sibling mockups or other approved filenames in `assets`.
For additions, reference earlier approvals and identify any superseded decisions.

Publication copies and hashes these files inside `NNN-product-approval/`.
Its number identifies the cycle.

### Contract review

The Reviewer hashes the exact published proposal.
`CHANGES_REQUESTED` sends the proposal back to the Implementer for revision and another review.
After `ACCEPT`, the Coordinator validates `--gate code` before implementation.

### Candidate handoff

Stop edits during handoff and review.
Commit task changes before handoff and record how to restore each checkout.
Handoff and delivery require clean checkouts, except for the untracked `.agent-workspace` symlink.
Isolate unrelated changes without discarding or committing them.

The script fingerprints HEAD, tracked diffs and nonignored untracked files across the listed Git roots.
Include submodule checkouts separately when relevant.
Keep task records outside those roots.

### Verification and retries

The Implementer and Reviewer each report every contract check ID exactly once.
Use `PASS` with proof, `FAIL` for a demonstrated violation or `BLOCKED` for missing proof.
Give a local filename relative to `TASK/evidence/`, or YAML `null` when blocked.
Describe the blocker, owner and retry condition.

The Reviewer uses the candidate digest reported by `status`.
If the checkout cannot be verified, mark both verdicts `BLOCKED`.

- A blocked review can be repeated on the same candidate.
- A failure needs a new handoff after fixes.
- A changed approach needs a new proposal.

### Delivery

Before delivery, the Coordinator validates `--gate deliver`.
Both verdicts and every independent check must pass, no blockers may remain, and the checkouts must still match.
Use the exact HEADs printed by this gate for landing.
Legacy uncommitted candidates remain readable but must reenter implementation.
After a pass, only the Coordinator may publish a `follow-up` to reopen implementation within the same scope.
This clears delivery eligibility until a new implementation handoff and independent pass.
Use a new approval for changed scope.

Humans confirm sign-off authenticity and evidence correctness.
Session labels alone cannot prove reviewer independence.

## Status and recovery

Read `status` and the linked records before reassigning work.
Check for active sessions first.

`validate` without a gate checks the stored history without needing live checkouts.
It does not authorize coding or delivery.
