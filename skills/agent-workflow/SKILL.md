---
name: agent-workflow
description: Coordinate one engineering task through a three-agent loop. Use when asked to run agent-workflow, coordinate an Implementer and independent Reviewer, or resume their recorded handoffs.
compatibility: Separate agent sessions and Python 3.10+ with PyYAML (or uv).
---

# One task, three roles

The main conversation is the Coordinator. Use separate Implementer and Reviewer sessions.
If assigned one of those roles, do only the requested step, publish its [handoff](handoffs.md), and return the record path to the Coordinator.

## Coordinator

1. Agree on the outcome, scope and applicable project criteria. For a clear fix, retain the original request. For a feature or open product choice, present the spec and relevant artifacts together and wait for explicit user approval to implement. Preserve that exact package and confirmation.
2. Choose one checkout and a private task directory outside product commits. Share their absolute paths, the requirement, project instructions, latest record and next action with both agents. Only one writer acts at a time. If independent sessions are unavailable, pause for a separate reviewer.
3. Relay the two exchanges below. Enforce the [handoff checks](handoffs.md) at each transition. Resolve missing inputs with the user. Changed requirements require renewed agreement and a new proposal.
4. Deliver only the independently reviewed candidate with passing quality and acceptance verdicts and no open blockers. Report evidence and limits. Publishing or merging requires separate authorization.

## Contract loop

- **Implementer:** Propose the approach and tradeoffs. Map every required outcome to a check with a stable ID, expected result, procedure and evidence. Wait for acceptance.
- **Reviewer:** Compare the exact proposal with the requirement, project criteria and available prerequisites. Record its SHA-256 and either `ACCEPT` or `CHANGES_REQUESTED` with reasons. Return changes to the Implementer for a new proposal.

## Implementation loop

- **Implementer:** Build against the accepted proposal, exercise its checks and hand off a reproducible candidate. Address findings by ID. Each fix needs a new handoff.
- **Reviewer:** Verify the candidate identity, inspect the changes and independently run the required checks. Apply the project's rubric and approved references. Record observations, evidence and separate quality and acceptance verdicts. Leave product edits to the Implementer.
- **Coordinator:** Route `FAIL` to the Implementer with stable finding IDs. For `BLOCKED`, identify the missing evidence, owner and retry condition. Resume review of the same candidate when available. A changed contract returns to the contract loop.
