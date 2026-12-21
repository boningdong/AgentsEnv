# Project setup

Give new and existing repositories independent copies of RedenCut's reusable engineering standards.
Keep the plugin language-independent and leave application scaffolding, runtime configuration, agent workflows and synchronization out of scope.

## Approaches

A GitHub template works for new repositories but leaves existing repositories to merge manually.
Generating every document would let the same principle vary across projects.
The approved approach uses a skill to copy four complete standards and adapt only the entry point to the repository.

## Implementation and acceptance

Bundle coding, architecture, file organization and testing documents with an `AGENTS.md` template under `plugins/project-setup/skills/project-setup/`.
The agent inspects the target, preserves local rules, asks before resolving conflicts and links each topic to its local source.
Verify that a new repository has four working links, a compatible repository retains its instructions, conflicts pause before writes and a second run produces no changes.
