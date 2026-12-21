# Coding standards

## Responsibility and naming

- Give each function one coherent operation at one level of abstraction.
  Keep orchestration separate from the details of each step.
- Split code when responsibilities diverge, regardless of line count.
  Give parallel operations a consistent structure so their differences are easy to see.
- Name concepts in the language of the domain.
  Use abbreviations only when their meaning is clear in context.

## Shared definitions

- Reuse the authoritative definition of a value or rule across workflows.
  If reaching it would violate a dependency boundary, reconsider where the definition belongs.
- Define shared error codes, event names and persisted identifiers in the contract that owns them.
  Preserve external values during internal renames.
  Leave one-off local strings near their use.

## Scripts and developer commands

- Keep short probes inline.
  Move branching, multi-step or independently testable scripts into dedicated files and pass dynamic values as data.
- Give related developer commands a documented entry point with explicit actions and targets.
  Keep dispatch separate from implementation and make downloads, prerequisites and persistent side effects clear.

## Comments

- Explain constraints, decisions, units, ownership or lifecycle details that the code cannot express clearly.
- Remove stale commentary and narration of obvious steps.
