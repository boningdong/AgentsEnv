# Version control standards

## Commits

Apply these rules on every branch, including development branches and `main` when working directly on it during initial project setup.

- Keep each commit focused on one topic.
  A larger feature can span several commits, each covering one coherent step.
- Keep each commit self-contained on top of its predecessors.
  The project must build and work as intended even if no later commit lands.
  Introduce a dependency before or in the same commit as its first use.
- Keep unfinished functionality disconnected from active code paths.
  For example, one commit can define a class and its interface while a later commit implements the behavior and connects it to callers.

## Pull requests

- Keep the branch for each pull request focused on one topic or feature, regardless of size.
  Every commit must contribute to that scope and follow the commit rules above.
- Before merging into `main`, check that the branch delivers its stated scope even if no follow-up pull request lands.
  A pull request can deliver just the groundwork for a feature if the project remains functional without the rest.
