# Agent Workflow reference

See the [one-minute overview](README.md) for the workflow and first request.

The [setup skill](skills/setup/SKILL.md) prepares the workspace and indexes your documents.
The [run skill](skills/run/SKILL.md) coordinates one task through proposal and implementation review.
The user and Coordinator agree on scope.
Separate Implementer and Reviewer sessions exchange numbered records.

```text
skills/
├── setup/
│   ├── SKILL.md          Discovery and confirmation
│   ├── documents.md      How to write project topics
│   ├── assets/guides/    Human and agent entry points
│   ├── scripts/          Workspace management and discovery
│   └── tests/
└── run/
    ├── SKILL.md          Execution context
    ├── roles/            Coordinator, Implementer and Reviewer
    ├── protocol.md       Handoffs, review gates and retries
    ├── assets/templates/ Five Markdown forms with required YAML fields
    ├── scripts/          Publish, validate and report status
    └── tests/
```

## Install

Use Git and `uv` with Python 3.10+.
The handoff publisher uses Unix file locking.

- OpenCode: link both `skills/setup/` and `skills/run/` under `~/.config/opencode/skills/` as `agent-workflow-setup` and `agent-workflow-run`.
- Claude Code: load `claude --plugin-dir /path/to/plugins/agent-workflow` and use `/agent-workflow:setup` or `/agent-workflow:run`.

## Set up a workspace

Ask “Use agent-workflow setup to link my checkout at ~/Projects/Editor.”
The agent inspects available project materials, asks about review criteria and permissions, then shows a plan for confirmation.
It writes project-specific Markdown after approval.

```text
Editor_Workspace/
├── README.md, AGENTS.md, CLAUDE.md
├── permissions.md             Operational boundaries
├── knowledge/                 Standards, references and procedures
├── evaluation/                Review criteria and expected proof
├── support/                   External resources
├── Editor/                    Linked, cloned or newly initialized Git repository
├── worktrees/                 Space for task checkouts
└── .agent-workspace/
    ├── workspace.yml          Registered repositories
    ├── indexes/               Generated knowledge.yml and evaluation.yml
    └── job-records/           Shared task histories
```

Add Markdown topics anywhere under `knowledge/` or `evaluation/`.
Each of those directories and `support/` has its own README.
The scanner skips hidden paths, symlinks and READMEs.
Open the outer workspace and ask for a change or a review.

### Let the agent maintain project information

Start small and add guidance as you work.
For example, say “Use this fixture for future export tests and document the expected output.”
The agent can save shared resources, update knowledge and review criteria, and report which files changed.
One-time requests stay with the task.

### Terminal commands

From this plugin folder, preview the layout first and apply it only after review.
These commands prepare the structure; the setup conversation handles document discovery and review criteria.

```sh
uv run skills/setup/scripts/workspace.py init ~/Editor_Workspace --link ~/Projects/Editor
uv run skills/setup/scripts/workspace.py init ~/Editor_Workspace --link ~/Projects/Editor --apply
uv run skills/setup/scripts/workspace.py refresh ~/Editor_Workspace
uv run skills/setup/scripts/workspace.py validate ~/Editor_Workspace
uv run skills/setup/scripts/workspace.py repair ~/Editor_Workspace
```

Combine repeated `--link PATH`, `--clone OWNER/REPO` or `--new NAME` options for multiple projects.
Use `--description TEXT` for the workspace purpose.
Linking shares the original checkout; cloning creates a separate copy.
`validate` is read-only, `refresh` rebuilds indexes, and `repair` restores missing guides and folders while preserving existing files.
Restore lost permissions, repositories and user-authored topics from trusted copies.

## Run a task

Run refreshes indexes before engineering and reads applicable documents from the assigned checkouts.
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
Run the offline tests from this plugin folder:

```sh
uv run --with pyyaml --with markdown-it-py python -m unittest discover -s skills/setup/tests
uv run --with pyyaml python -m unittest discover -s skills/run/tests
```
