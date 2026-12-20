# Agent Workflow

The `run` skill coordinates one task through proposal and implementation review.
The user and Coordinator agree on scope.
Separate Implementer and Reviewer sessions exchange numbered records.

```text
skills/run/
├── SKILL.md          Entry point and execution context
├── roles/
│   ├── coordinator.md   Approvals, dispatch and delivery
│   ├── implementer.md   Proposal, implementation and fixes
│   └── reviewer.md      Independent review and verdicts
├── protocol.md       Handoffs, review gates and retries
├── assets/templates/ Five Markdown forms with required YAML fields
├── scripts/handoff.py  Publish, validate and report status
└── tests/            Offline checks for the protocol
```

## Use an existing workspace

The publisher uses Unix file locking, Git and Python 3.10+ with PyYAML.

- OpenCode: link `skills/run/` as `~/.config/opencode/skills/agent-workflow-run` and use `@agent-workflow-run`.
- Claude Code: load `claude --plugin-dir /path/to/plugins/agent-workflow` and use `/agent-workflow:run`.

Workspace setup supplies the checkouts and project rules.
`run` uses `.agent-workspace/job-records/<task-id>/` for drafts, evidence and shared history across checkouts.
It does not provision the workspace or create worktrees.

## Read a task's history

```text
001-product-approval/             Spec, mockups and sign-off
002-contract-proposal.md          Implementer proposes checks
003-contract-review.md            Reviewer accepts
004-implementation-handoff.md     Implementer identifies candidate
005-implementation-review.md      Reviewer requests a fix
006-implementation-handoff.md     Implementer submits the fix
007-implementation-review.md      Reviewer passes it
008-product-approval/             User approves an addition
```

Each sign-off starts a cycle.
Record what changed and which earlier decisions still apply.

**Never edit or renumber history.**
Publish through [the protocol](skills/run/protocol.md).
For an older task without numbered approval packages, preserve its records and start the new format in a fresh task directory.

## Verification

The script checks session IDs for reuse across roles, local evidence paths and Git checkout fingerprints.
It cannot authenticate the people or sessions, judge the proof or prevent manual edits.
Humans confirm sign-off and evidence quality.
The Coordinator verifies sessions are independent.

See [role instructions](skills/run/SKILL.md).
Run tests from this folder with `uv run --with pyyaml python -m unittest discover -s skills/run/tests`.
