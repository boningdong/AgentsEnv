# Resume or pause

Read [numbered history](handoffs.md) before relying on state.
Rebuild stale state from the newest entry and its linked approvals, proposal and handoff.
Treat `coordinator` in older records as `orchestrator`. If history is empty, start from the recorded request.
Check for an active owner before replacing a session. Inspect existing changes and commits before repeating work.

- **Changed scope:** Return to [requirements](requirements.md) and keep the previous history.
- **Blocked check:** Record what is missing, who can restore it and when to retry. Recheck the same candidate unless a new handoff supersedes it.
- **Disagreement:** After two unsuccessful review rounds on the same finding, send the Orchestrator the evidence, options and decision needed.
- **Checkout mismatch:** Preserve local edits. Use a separate restored copy for review. If the candidate cannot be reproduced, mark both verdicts `BLOCKED`.

Before a requested cleanup, archive required records, snapshots and evidence outside the worktree and check their links.
