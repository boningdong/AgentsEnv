# Project setup

Ask your agent: “Set up project standards in `~/Projects/Atlas`.”
The [skill](skills/project-setup/SKILL.md) creates a local [AGENTS.md](skills/project-setup/templates/AGENTS.md) that links to these engineering standards:

- [Coding](skills/project-setup/standards/coding-standards.md): responsibilities, names, identifiers and scripts.
- [Architecture](skills/project-setup/standards/architecture-standards.md): boundaries, state and persistence.
- [File organization](skills/project-setup/standards/file-organization-standards.md): file names and directory hierarchy.
- [Testing](skills/project-setup/standards/testing-standards.md): test scope, regression cases and verification.
- [Version control](skills/project-setup/standards/version-control-standards.md): self-contained commits and pull requests.

## Use the skill

For OpenCode, run these commands from the AgentsEnv repository root, then start a new session:

```sh
mkdir -p ~/.config/opencode/skills
ln -s "$PWD/plugins/project-setup/skills/project-setup" ~/.config/opencode/skills/project-setup
```

Invoke `@project-setup` with the target directory.

For Claude Code, start `claude --plugin-dir ~/AgentsEnv/plugins/project-setup` from the target project and invoke `/project-setup:project-setup`.

## What happens on subsequent runs

New projects receive independent files in `docs/`.
Existing projects keep their own paths and rules.
The agent adds missing guidance and asks before writing if rules conflict.
Review the diff: the agent compares meaning, so equivalent rules may use different words.

Edit the bundled standards to change defaults for future projects.
Existing copies change only when edited locally or when you explicitly run setup again.
Rerunning setup can reintroduce omitted guidance; it does not track versions or propagate upstream deletions.
