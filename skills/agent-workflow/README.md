# Agent Workflow

One portable skill for project setup, ticket planning, implementation and independent review.
Use Git, Python 3.10+ and [uv](https://docs.astral.sh/uv/). GitHub Issues is optional and requires repository access.

## Install

Link the whole `agent-workflow` folder from the AgentsEnv repository into your agent’s skill directory.
For OpenCode, Codex and Pi:

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/agent-workflow" ~/.agents/skills/agent-workflow
```

For Claude Code use `~/.claude/skills` instead. For one project use `.agents/skills` or `.claude/skills` under the outer workspace.
Open the outer workspace in the agent. Independent review requires separate sessions; Pi may need a delegation extension.

## Start

Ask “Use agent-workflow setup to link my existing checkout at ~/Projects/CityBuilder.”
The agent inspects the project, proposes settings and asks about gaps before you confirm.
You can also run setup directly from AgentsEnv:

```sh
uv run skills/agent-workflow/scripts/setup.py ~/Projects/CityBuilder_Workspace
```

Setup supports a linked checkout, a GitHub clone or a new local Git repository.
Rerun with `--refresh` to look for more references. Use the menu to add or remove rules, links, checks and gaps.
On confirmation, setup upgrades older workspaces and moves inline supplements into Markdown topic files.
For example, `evaluation/index.yml` can link to `workspace:evaluation/ui-acceptance.md`.
Add related instructions to the same document. Removing the link preserves the document.
Setup creates missing `AGENTS.md` and `CLAUDE.md` files so agents can route ordinary requests to this skill.
Existing instructions and READMEs are preserved. Check routing if you maintain your own instructions.

```text
CityBuilder_Workspace/
├── README.md
├── .agent-workspace/
│   ├── workspace.yml
│   ├── permissions.yml
│   ├── knowledge/index.yml
│   ├── operations/index.yml
│   └── evaluation/index.yml
├── CityBuilder/
├── support/
└── worktrees/
```

Each generated settings directory, `support/` and `worktrees/` has its own short guide.
See [the workspace contract](instructions/workspace.md) for path conventions and configuration examples.

## Work on a ticket

Open the outer workspace and ask “What's in progress?” or “Help me fix the export bug.”
Requests are local by default, even for GitHub clones.
Setup asks how to evaluate this project. Add criteria later by saying, for example, “Require screenshots for future layout changes.”
Each ticket starts from a committed base and gets a separate checkout under `worktrees/`.
The batch tracker lives in `.agent-workspace/batches/`. Ticket evidence and history stay inside each checkout.
The workflow ends with a reviewed candidate. Publishing and merging are separate actions.

## How the skill fits together

[`SKILL.md`](SKILL.md) routes requests to [setup](instructions/setup/workflow.md) or [run](instructions/run/workflow.md).
The [Orchestrator](instructions/roles/orchestrator.md) handles requirements for a standalone ticket and starts an [Implementer](instructions/roles/implementer.md) and an independent [Reviewer](instructions/roles/reviewer.md).
For a batch, the [Batch Orchestrator](instructions/roles/batch-orchestrator.md) owns the user conversation and delegates each approved ticket to its own Orchestrator.
Both use [the same requirements process](instructions/run/requirements.md).

`instructions/runtimes/` describes how to start and resume sessions on each host.
`scripts/` manages settings and checkouts. `assets/guides/` supplies the generated READMEs.

### Engineering handoffs

See [handoff rules](instructions/run/handoffs.md) and [record templates](assets/templates/) for the required exchange between roles.
`scripts/handoff.py` validates the records before coding and delivery.
The project defines review criteria in `.agent-workspace/evaluation/index.yml` alongside the agreed task requirements.

## Verify locally

```sh
uv run --with pyyaml python skills/agent-workflow/tests/test_workspace.py -v
```
