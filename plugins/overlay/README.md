# Overlay

Choose a communication style for the current conversation.
Activate either profile or both, then ask in plain language to turn one off.
The preferences rely on conversation context and do not change project instructions.

| Profile                 | OpenCode                | Claude Code             |
| ----------------------- | ----------------------- | ----------------------- |
| One minute per question | `@overlay-impatient`    | `/overlay:impatient`    |
| Visual map              | `@overlay-visual-first` | `/overlay:visual-first` |

The impatient profile aims for about one minute of reading per independent question.
Simple answers can be shorter, and complex answers can take longer when needed for clarity.

## OpenCode

The `overlay-*` links in `AgentsEnv/skills/` expose the profiles when that directory is linked to `~/.config/opencode/skills/`.
For a separate OpenCode skills directory, run this from `plugins/overlay/`:

```sh
mkdir -p ~/.config/opencode/skills
for profile in skills/*/; do
  ln -sfn "$PWD/${profile%/}" "$HOME/.config/opencode/skills/overlay-$(basename "$profile")"
done
```

Example: `@overlay-impatient @overlay-visual-first Explain how a cache miss works.`

## Claude Code

Run `claude --plugin-dir ~/AgentsEnv/plugins/overlay` from any project.
Invoke each desired profile as a separate slash command in the same session.
