# Architecture standards

## Design principles

- Fix shared causes where they arise.
  Introduce an exception only when the required behavior genuinely differs.
- Give each subsystem a clear responsibility and identify the decisions it owns.
  Callers should be able to use its public contract without knowing its internal representation.

## Boundaries

- Assign ownership of external resources and privileged operations to the subsystem responsible for them.
  Expose only the operations its callers need.
- Define what crosses a boundary, including valid inputs, results and failure conditions.
  When a contract changes, check its producers and consumers together.

## State and persistence

- Identify the authoritative owner of each piece of state.
  Derive other views from it and define when cached copies become invalid.
- Distinguish temporary previews and drafts from committed changes.
  Make it clear which action makes a change durable.
- Use stable identities for objects that can move or change names.
  When changing a stored format, decide how existing data will be read or migrated before writing the new format.
