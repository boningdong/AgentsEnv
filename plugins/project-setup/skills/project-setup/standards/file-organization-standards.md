# File organization standards

## Clear names

- Name files and directories after their responsibility or contents.
  Prefer a specific domain name over `misc`, `common` or `utils`.
- Follow established project naming conventions and preserve names required by tools.
  Apply new conventions to new files and handle broad renames separately.

## File boundaries

- Keep each file focused on one cohesive responsibility, even when the file is short.
- Keep closely related private helpers and types alongside their owner.
  Separate them when they gain an independent purpose.

## Directory hierarchy

- Use parent directories to identify subsystems and child directories to refine their responsibilities.
  Keep siblings at comparable levels of abstraction.
- Add nesting when it communicates a meaningful boundary.
  Make implementation files, test fixtures and generated outputs easy to distinguish.
