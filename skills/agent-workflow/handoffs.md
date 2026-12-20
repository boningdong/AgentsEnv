# Handoffs for one task

Keep one `history/` in the task directory. Each author appends the next numbered entry without replacing earlier records.
Keep supporting evidence and requirements beside history. Use paths relative to the task directory for records.
Each proposal cites the retained request or approved spec and any relevant assets.

| Author | Example entry | Required format |
| --- | --- | --- |
| Implementer | `001-contract-proposal.md` | [Contract](assets/templates/contract.md) |
| Reviewer | `002-contract-review.md` | [Contract review](assets/templates/contract-review.md) |
| Implementer | `003-implementation-handoff.yaml` | [Candidate and results](assets/templates/implementation-handoff.yaml) |
| Reviewer | `004-implementation-review.md` | [Independent review](assets/templates/implementation-review.md) |

Keep these suffixes when repeating a step. Replace all placeholders, quote dates and keep the YAML fields exact.
The Markdown body is free-form. The project and agreed task determine the criteria.
Use the same absolute checkout path and base revision throughout an exchange.
Identify the candidate by commit or retained snapshot digest. Include restoration steps and all relevant uncommitted files.
Both result lists cover exactly the contract check IDs. Use `addressed` and `open_blockers` for finding IDs.
Record `PASS` with evidence, `FAIL` for an observed violation, or `BLOCKED` for missing proof.

## Coordinator checks

Run `uv run /path/to/agent-workflow/scripts/handoff.py TASK` after each entry, using the absolute task directory.
Append `--gate code` before initial coding or coding against a revised proposal, and `--gate deliver` before delivery.
Stop on validation errors. Have the author append a corrected record.

The script checks the recorded exchange. Independently verify user approval, evidence, reviewer independence and that the actual candidate still matches.
On resume, read the latest numbered record and its linked predecessors. Check for active work before reassigning.
For status alone, report the current decision and next action without writing or dispatching.
