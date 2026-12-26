# Coordinator records

Use the resolved `WORKSPACE/.agent-workspace/job-records/<task-id>` as TASK outside all disposable paths.
Only the [Coordinator](coordinator.md) writes these operational records.
Use [records.py](records.py) from this directory with absolute paths:

```sh
uv run records.py TASK resources init
uv run records.py TASK landing init
uv run records.py TASK resources save DRAFT.yml
uv run records.py TASK landing save DRAFT.yml
```

Initialize resources before engineering, landing only when requested.
`init` preserves existing files.
Copy the current record to a separate draft, edit it without changing `revision`, save and reread.
On stale revision, reconcile against the latest file.
Save before external actions and after observing results.
Never store secrets or infer authorization from YAML alone.
History, user instructions and live provider state take precedence.

## resources.yml

Register each allocation immediately with a new key under `resources`; retain completed entries.
Record only resources created for this task or batch.
If identity or ownership is uncertain, record the limitation and retain the resource.

```yaml
resources:
  export-build:
    kind: output
    identity: "123:456"
    location: /workspace/worktrees/export/build
    root: /workspace/worktrees/export
    owner: export
    proof: "Created empty for this task by the Implementer; build log in evidence/build.log"
    created: "2026-12-25T12:00:00Z"
    consumers: [export]
    status: active
    attempt: null
    reason: null
```

- `output`: canonical absolute path, verified enclosing task checkout or dedicated build root, and `st_dev:st_ino` from Python `os.stat` at creation.
- `worktree`: same filesystem identity and canonical path; add `common_dir` from `git rev-parse --path-format=absolute --git-common-dir` instead of `root`.
  Record the creation command and starting commit in `proof`.
- `container` or `image`: Docker context as `location`, full immutable Docker ID as `identity`.
  Apply `agent-workflow.owner=<owner>` at creation when permitted; retain unlabeled resources.

Use the task ID as `owner` for private resources.
For a batch, choose a distinct batch ID and one owning task manifest.
Set `batch` to that ID, `members` to a complete list such as `[{task: export, finished: false}, {task: import, finished: false}]`, and use the batch ID as shared resource owner.
Add `{task: export, key: export-build}` to each consuming task's `references` pointing to the owning manifest.
Track active consumers there, including other sessions.
Release a consumer only when that usage ends.
Mark members finished on verified merge or explicit retirement, never on local review alone.
Revisit the owner on each member's cleanup, including the last member.

## landing.yml

Set `request` to the user's landing instruction and source, `mode` to `manual` unless explicitly authorized for `auto`.
Default `retry_limit` is two; apply a project override from project instructions.
Use a stable PR key under `prs` per repository and branch, including every intended PR before the first push.

```yaml
prs:
  export:
    repo: org/editor
    target: main
    branch: feature/export
    candidate: "delivery gate candidate digest"
    head: "full verified Git commit ID"
    url: null
    checks: pending
    review: pending
    feedback: []
    approval: null
    merged: null
```

Keep `feedback` as unresolved finding IDs or links, and preserve evidence of CI, review and approval in TASK/evidence.
Set `checks` and `review` to `pass` only from current provider evidence.
Record manual approval as the exact head, and `merged` as `{head: reviewed-sha, commit: merge-sha, time: timestamp}` from the verified remote result.
Changing PR identity resets readiness on save.
Never rewrite completed PRs or drop entries during recovery.
Use [land](../skills/land/SKILL.md) for retry counters and readiness checks.
