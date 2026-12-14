# Agent Workflow design

## Goal

Package RedenCut’s multi-role development workflow as `agent-workflow`, so a user can connect a new project to its own verification tools and then work on a ticket or batch without assembling agent sessions by hand.
First-release targets are OpenCode and Claude Code, with OpenCode verified first.
Keep the skill files, setup wizard, configuration, and ticket records portable so Codex and other environments can be added separately.

## Approaches considered

- **Chat-led setup:** Easy to use within an agent session, but the model would control which questions get asked and whether an answer counts as complete.
- **Script-led setup:** A terminal wizard owns the interview, validation, preview, and confirmation. A model can suggest how to structure free text without controlling setup. This is the chosen setup design.
- **Runner strategy:** Separate copies would diverge; a universal agent service would add another process and API to maintain. Share the workflow and use each supported host’s native way to start and resume roles.

## User flow

1. Install the bundle globally or make it discoverable in a workspace via the host’s supported skill location. Use `setup` and `run` as the shared entry points, with host-native command syntax.
2. `setup` starts or points the user to the same terminal wizard. The setup skill explains how to start it in a user-owned terminal if the host cannot present an interactive terminal. Setup is complete when the user confirms the wizard’s preview and the configuration is saved.
3. The wizard explains two source choices: clone a GitHub repository into the workspace, or link an existing local Git checkout into the workspace. It shows the destination and, for a symlink, the original checkout it will point to.
4. The wizard detects the repo and remote information it can, asks about gaps, and offers choices and free-text input. The user can rerun setup to update individual settings without editing YAML or restarting the interview.
5. `run` accepts a single request or a batch. A status question reads the tracker and task records without starting agents or modifying tickets. If setup is missing, show how to launch the wizard and how to continue with the original request once it is complete.

## Setup and workspace

The script owns the required fields, conditional questions, path and value checks, change preview, and final write. It receives confirmation directly from the user in the wizard.
A free-text response can be kept as a project note or named reference. If the user wants a model to turn it into a rule, the skill can propose structured values for the wizard to show for confirmation; model access is optional for setup.
Check the source and destination before making changes. Never replace an existing checkout, link, or unrelated file. A failed setup must be retryable without overwriting the last confirmed configuration.

```text
CityBuilder_Workspace/
├── .agent-workspace/
│   ├── workspace.yml
│   └── batches/
├── CityBuilder/                     # clone or symlink to a local checkout
├── support/                         # optional; existing tools may live anywhere
└── worktrees/
    └── <ticket>/
        └── .agent-workspace/
            └── <ticket>/            # spec, contract, handoff, state, review history
```

`workspace.yml` records the source checkout, ticket source (GitHub or local), verification entry points and their conditions, and named references such as helper scripts and documents.
Prefer workspace-relative paths for resources under the workspace. Allow external paths for existing tools and documents.
Require an explicit answer for ticket source and verification, including an unavailable verification method when applicable. Support optional project-specific notes and references without requiring a new schema field for every project type.
Keep credentials in the existing Git or GitHub authentication tools rather than in the configuration file.

## Ticket workflow

Use `docs/agent-development-workflow.md` in RedenCut at revision `ee596c83f6bd0d8b2e7d905d16b8111864172130` as the source for role responsibilities, approval gates, candidate handoffs, the review loop, and recovery rules. Its linked role instructions and rubrics give examples; project-specific UI checks and Docker rules do not carry over.
The parent conversation coordinates a standalone ticket and acts as Planner when a product spec is needed. A batch has a user-facing Batch Coordinator and a Coordinator for each dispatched ticket.
The Batch Coordinator records ticket dependencies and dispatches approved tickets when their dependencies are ready. It routes requirements changes and decisions requiring the user back through the main conversation and relays the recorded decision to the ticket Coordinator.
Where there is a spec, get human approval of the exact spec and any required references. A clear request can serve as the requirement for a simple fix.
The Implementer proposes the contract and checks, the Reviewer reviews the exact proposal before coding, and the Implementer hands off a named commit or reproducible snapshot. The Reviewer checks that candidate independently and records code quality and acceptance verdicts with evidence.

Use worktree-local ticket records and an outer batch tracker. Save each decision or handoff before advancing the recorded stage. Resume from these records and the exact candidate even if an earlier chat session is unavailable.
Point the batch tracker to the ticket’s records rather than copying engineering state into it. Archive records and evidence that need to be retained before removing a ticket worktree.
Read local ticket records and, when configured and available, GitHub issues for status or backlog questions. Start work only on user-selected issues or requests, and reuse the existing record when the user returns to a known ticket.
Keep plain-language requests local unless the user explicitly asks to publish a GitHub issue. Completion means reporting the reviewed candidate and evidence; pushing, opening a pull request, merging, closing an issue, and removing a worktree are separate user-directed actions.
An unavailable required verification check stays `BLOCKED`. Optional or out-of-scope checks need a stated reason and cannot substitute for a required check.

## Boundaries and verification

Share the role instructions, review record and generic rubric, worktree and handoff rules, and configuration semantics. Projects provide their own standards, commands, fixtures, environments, and acceptance evidence.
Host integrations own entry-point discovery and agent launch/resume. Use one bundled copy of each `SKILL.md`; host packaging refers to those skills.
Do not require a new MCP server, an external agent service, or migration of the RedenCut repo for the first release. Use harmless fixture projects for verification.

Verify both setup paths (clone and link), updating an existing configuration, and checking that a canceled or failed setup preserves existing work.
In each supported host, verify that the coordinator can dispatch and resume work from task records, that the Implementer and Reviewer run in separate sessions against the identified worktree, and that a blocked prerequisite is reported without claiming acceptance. Exercise the single-ticket and batch paths on OpenCode before verifying Claude Code.
The builder can choose script language, YAML library, exact field names and terminal controls, packaging details, and which native session facilities fit each host.
