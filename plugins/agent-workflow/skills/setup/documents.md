# Workspace documents

Use ordinary Markdown with a descriptive heading and a short opening paragraph about when the topic applies.
No frontmatter or registration is required.
Keep related information together, reusing existing topics and headings where possible.

## Where to write

- `knowledge/`: Explain the system, standards, tools, prerequisites, procedures and safe cleanup.
- `evaluation/`: Explain when a review criterion applies, what to compare and what evidence demonstrates success.
- `support/`: Keep external resources here and link them from a knowledge document with instructions.
- `permissions.md`: Record confirmed restrictions and approval boundaries.

Prefer ordinary relative links to existing authoritative documents.
If a topic is already covered, write a short pointer explaining when to consult the original source.
For repository links, use the registered folder names so Run can resolve them against the assigned worktrees.
Mark conflicts or unverified procedures explicitly.

## Example: a layout review

In `knowledge/ui.md`, link `../Project_Repo/docs/design.md` and describe how to open the application with sample data.
In `evaluation/layout.md`, link `../knowledge/ui.md` and specify the applicable design rule, test scenario and proof the user approved.
Keep detailed standards in their original source.

## Discovery and updates

`refresh` scans both topic trees recursively for visible `.md` files, excluding READMEs, hidden paths and symlinks.
It records workspace-relative paths, titles, opening paragraphs and section headings under `.agent-workspace/indexes/`.
Agents follow relevant links themselves.
Do not edit the generated YAML.

## Maintain the workspace during conversation

When the user gives a clear ongoing instruction, update the relevant topic without requiring a separate setup request.
For a newly discovered convention or repeated workaround, propose saving it if its intended scope is unclear.
Keep task-specific directions in the task.
Confirm changes to permissions and resolve conflicting or ambiguous scope before persisting.
Never store credentials or infer lasting authority from a one-time request.

When asked to add a shared resource, keep the supplied file in `support/` and link it from the relevant knowledge topic.
Preserve the original and avoid overwriting existing resources.
Document prerequisites and safe usage without running the resource merely to register it.

Refresh and validate the indexes after updates.

## Confirm saved changes

After every update to `knowledge/`, `evaluation/` or `support/`, the user-facing agent gives one short confirmation covering the related changes.
Name what changed and where it was saved.
If a write or refresh failed, say what succeeded and what remains unresolved.
Skip routine index-only notifications.

Example: “Saved `support/sample.csv` and added the expected export rows to `evaluation/export.md`.”
