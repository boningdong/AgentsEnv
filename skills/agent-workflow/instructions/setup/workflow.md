# Set up a workspace

Aim for 2–4 responses. Start with an estimate: “A typical existing project takes about 2–5 minutes, plus cloning or special tooling. I'll check the project first and show you what will change.”
This is an estimate, not a deadline. Skip questions already answered.

## Identify

Ask once for a checkout path, GitHub URL or new project name and short description.
Suggest an outer workspace next to the checkout. Explain that a link shares existing files; cloning creates a separate checkout.
Group any decisions about cloning, initialization and GitHub issue tracking into one follow-up.
Default to local requests. Enable GitHub Issues only when requested.
Issue tracking alone never authorizes publishing changes.

## Discover and fill gaps

Read [discovery guidance](discovery.md) and the [workspace contract](../workspace.md).
For remote-only projects, inspect the default branch if accessible. Otherwise defer discovery until checkout and refresh.
Group material gaps and conflicts to minimize interruptions.
Always summarize discovered criteria and ask what else the user wants reviewed, checked or retained as evidence, even when existing rubrics look complete.
Wait for an answer. Explain that no additions are necessary now and that the user can add criteria over time.
Save the project-specific answer in Evaluation. Do not offer to build testing infrastructure during setup.
Collect links and additions together. Leave nonessential unknowns as gaps.

## Preview and confirm

Prepare a temporary suggestions file when needed. Use absolute, safely quoted paths and one source option:

```sh
uv run /path/to/scripts/setup.py ROOT --link CHECKOUT --suggestions DRAFT --preview
```

- Replace `--link CHECKOUT` with `--clone OWNER/REPO` or `--new NAME --description TEXT` as needed.
- For an existing workspace, omit source options. Use `--refresh` to discover additional links. `--tickets local` or `--tickets OWNER/REPO` changes the tracker.
- Omit `--suggestions` if unnecessary. Never include credentials.

Show the checkout target, tracker, proposed references, supplements, checks, permissions, unresolved items and which guides and workspace instructions will be created.
Ask the user to confirm. Only then rerun the identical command replacing `--preview` with `--apply PREVIEW_ID`.
If the draft or settings changed, present the new preview before saving.
For a user-driven terminal session, omit both flags. Use the terminal editor to remove outdated entries.

Run `scripts/ticket.py --workspace ROOT status` with `uv run` after saving. Distinguish configured settings from tested capabilities.
For a new repository explain that ticket worktrees require a first commit.
Check whether the outer workspace's AGENTS.md and CLAUDE.md route requests to the skill and whether the intended runtime can discover it there.
If routing is missing, suggest a merge into existing instructions. If discovery is uncertain, explain how to [install the skill](../../README.md#install) and verify with a natural status question.
Return to any pending [ticket request](../run/workflow.md), or suggest “What's in progress?”
