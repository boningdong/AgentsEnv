# AgentsEnv

This repository is the single source of truth for my global agent instructions.
`./setup` links those instructions into each agent CLI installed on the machine, so every agent reads the same rules.

```
AgentsEnv/                                 agent config directories
├── AGENTS.md  ──symlink──▶  ~/.config/opencode/AGENTS.md
│                            ~/.codex/AGENTS.md
│                            ~/.claude/CLAUDE.md
│                            ~/.pi/agent/AGENTS.md
└── docs/      ──symlink──▶  the same four directories /docs
```

Editing a file in this repository changes it for every configured agent immediately.
Nothing is copied, so there is no re-sync step and no drift between agents.

## Project setup

Use [project-setup](plugins/project-setup/README.md) to create or extend a project's `AGENTS.md` and local engineering standards.

## Agent Workflow

Use [agent-workflow](plugins/agent-workflow/README.md) to set up a workspace and coordinate changes through proposal, implementation and independent review.

## Quick start

```bash
./setup          # interactive: scan, pick, install, verify
./setup --list   # show what exists on this machine, change nothing
```

Anything already sitting at a target path is renamed to `<name>.bak-<timestamp>` before the link is written.
Nothing is deleted.

## Supported environments

| Environment   | Config directory                         | Instruction file   |
| ------------- | ---------------------------------------- | ------------------ |
| `opencode`    | `~/.config/opencode`                     | `AGENTS.md`        |
| `codex`       | `~/.codex`                               | `AGENTS.md`        |
| `claude`      | `~/.claude`                              | `CLAUDE.md`        |
| `deepseek`    | `~/.deepseek`, then `~/.config/deepseek` | `AGENTS.md`        |
| `pi`          | `~/.pi/agent`                            | `AGENTS.md`        |

Each environment also gets `docs/` linked beside its instruction file.

## Usage

### Interactive setup

```bash
./setup
```

The picker shows its key bindings in the footer.

### Non-interactive setup

```bash
./setup --env codex,claude --yes
```

### Inspecting the current state

```bash
./setup --list      # detected environments and their link state
./setup --dry-run   # the full plan, without writing
```

Run `./setup --help` for every flag, the output symbol legend, and exit codes.

## Requirements

- Python 3.10 or newer, with no third-party packages.
- A POSIX terminal (Linux or macOS) that supports ANSI colors and the alternate screen.
- Windows is not supported because the picker uses `termios`.

## Layout of the code

| File                        | Responsibility                                                   |
| --------------------------- | ---------------------------------------------------------------- |
| `setup`                     | Finds `python3` and hands over to `scripts/setup.py`             |
| `scripts/setup.py`          | Argument parsing, the setup stages, and all user-visible output  |
| `scripts/environments.py`   | Environment definitions, detection, and link inspection          |
| `scripts/installer.py`      | Component expansion, backups, symlink creation, verification     |
| `scripts/ui.py`             | Colors, spinner, width-aware text, summary box, arrow-key picker |

`setup.py` imports all three modules; `installer.py` imports `environments.py`; `ui.py` imports nothing local.

## Reverting a setup

Remove the link and restore its backup:

```bash
rm ~/.codex/AGENTS.md
mv ~/.codex/AGENTS.md.bak-20261209-125226 ~/.codex/AGENTS.md
```
