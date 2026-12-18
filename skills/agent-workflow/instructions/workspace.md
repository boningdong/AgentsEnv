# Workspace contract, version 3

The outer `.agent-workspace/` contains five required files.
Each has `version: 3`. All sections below the identity file have three lists of strings: `references`, `supplements` and `gaps`.
Empty lists are valid. A verification policy needs at least one check, reference, instruction or explicit gap.

| File | Required keys | Use |
| --- | --- | --- |
| `workspace.yml` | `project`, `source`, `tickets` | Project name and description, checkout and tracker |
| `knowledge/index.yml` | `overview`, `development`, `architecture`, `materials` | Standards, system boundaries and domain references |
| `operations/index.yml` | `capabilities` | Tools, procedures, prerequisites and shared resources |
| `evaluation/index.yml` | `rubrics`, `verification`, `checks` | Quality standards and checks; `checks` is a list of records |
| `permissions.yml` | `permissions` | Actions that are forbidden or need approval |

Use linked sources and supplements together. A gap is not an exemption.
Confirm the relevant rules before engineering. If sources disagree, ask the user.
An empty permissions section grants no additional authority.
The Orchestrator schedules exclusive resources for a ticket. The Batch Orchestrator resolves conflicts across tickets.
Agents must follow runtime permissions as well.

## Paths

- `repo:` resolves from the current ticket checkout, or the main checkout during setup.
- `workspace:` resolves from the outer `.agent-workspace/`. Cross-references between indexes are allowed.
- `support:` resolves from the shared `support/` folder.
- External documents may use absolute paths or HTTP(S) URLs.

Use `references` for existing sources. Every saved `supplements` entry must link to a workspace Markdown topic, even for a single sentence.
Keep one document per coherent topic. Use lowercase slugs under `knowledge/`, `operations/`, `evaluation/` or at the settings root for permissions.
For example, `rubrics.supplements: [workspace:evaluation/ui-acceptance.md]` points to the project's UI review instructions.
Read the linked documents before applying rules, especially permissions. If a required supplement is missing, pause affected work until restored.
Read only the relevant linked material. Report missing sources and block checks that depend on unavailable information.

## Incremental updates

The user-facing Orchestrator saves clear, reusable instructions from the user as they arise.
Add standards to Knowledge, tools and delivery destinations to Operations, and review criteria or evidence to Evaluation.
Use the additive suggestions format below with the existing workspace's setup preview and apply mechanism.
For explicit ongoing instructions, the request itself authorizes that addition. Check the preview for unrelated changes before applying.
Tell the user what changed and which file was updated. If saving fails, say so.

Keep one-off directions on the task. Never infer future permission to push, merge or operate equipment.
Clarify ambiguous scope or conflicts before persisting. Use confirmed setup for permission changes and replacements.
If changed criteria affect active work, notify the roles and renew the contract and review before acceptance.

## Suggestions for setup

The draft is an additive subset of sections, without version or identity fields.
Inspect existing topics first. To append to `evaluation/ui-acceptance.md`, supply `{topic: ui-acceptance, text: Check both themes.}` under `rubrics.supplements`.
Setup creates the document when first registered. A plain sentence in a draft or terminal input uses the section name as the topic.
To register an existing document without edits, pass its `workspace:` link. Removing a link leaves the file intact.
Use any combination of references, supplements and gaps per section.
Each check needs all four fields. `unavailable` means required but currently blocked.
`when` and `procedure` describe what agents should do; setup never executes them.

```yaml
development:
  references: [repo:CONTRIBUTING.md]
  supplements: [Justify new dependencies.]
capabilities:
  references: [support:bench.md]
  supplements: [Only one ticket can use the board at a time.]
rubrics:
  references: [repo:docs/review.md]
  supplements:
    - topic: firmware-review
      text: Apply the development standards to firmware changes.
verification:
  gaps: [Ask Lee for the calibration record.]
checks:
  - status: required
    when: Timing changes
    procedure: Follow the bench guide for the candidate firmware.
    evidence: Trace compared with the documented timing limits.
permissions:
  supplements: [Ask before flashing the board.]
```

Check status is `required`, `optional` or `unavailable`.
The script validates the record shape and reports missing local paths. Agents assess applicability, content, access and readiness.
