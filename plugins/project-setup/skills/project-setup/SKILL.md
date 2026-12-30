---
name: project-setup
description: Set up a project's AGENTS.md and local engineering standards. Use when initializing repository instructions, adopting the shared coding, architecture, file organization, testing and version control standards, or integrating them into an existing project. Skip application scaffolding and dependency installation.
---

# Project setup

Give the target project a self-contained `AGENTS.md` that points to its own engineering standards.
You own inspection, integration and verification; the user decides conflicts.

## Inspect before writing

Use the project directory the user names, otherwise the current project root.
Ask if the target is ambiguous.
Read its instructions, README, linked policies and relevant documentation, including existing work in progress.
Read [the template](templates/AGENTS.md) and every file in `standards/` beside this skill.
The template's links describe destinations relative to the target `AGENTS.md`.

Map each topic to its existing authoritative document or, if absent, to the template's default path.
Compare rules by meaning, including rules already in `AGENTS.md`.
Treat stricter compatible requirements as covering the shared rule.
If a rule contradicts local policy, show both rules and their sources, recommend a resolution and wait for the user's choice **before writing any files**.
Also pause if authoritative sources disagree, a path is occupied by unrelated content, or a write would follow a symlink outside the project.

## Integrate

- Copy a missing standard verbatim into `docs/` when there is no local overlap.
  Where rules overlap, retain the local wording and add only missing compatible guidance under the relevant headings.
  Reuse existing documents in place, even under different names.
  If guidance lives inline, keep it there and link to the section as appropriate.
- For a new `AGENTS.md`, replace `{{project}}` with the documented name or directory name.
  Replace `{{scope}}` with one sentence grounded in the user's request or project documentation; omit the scope section if unknown.
  For an existing file, preserve its layout and instructions and merge only missing guidance and links.
- Point each topic to the actual local source with a relative Markdown link.
  Keep established links when they already serve that purpose.
  Never link back to the installed skill or invent architecture, commands or project rules.

Leave unrelated files untouched.
Projects own their copies; do not reset edits, synchronize deletions or install tooling.

## Verify

Read back the result and resolve each standards link and any section anchor from the project root.
Check for missing topics, duplicate instructions, unresolved placeholders and lost local rules.
Repeat the comparison without writing: if it proposes another edit, resolve the discrepancy before finishing.
Report created, merged and unchanged files, verification results and any remaining uncertainty.
