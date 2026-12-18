# Reviewer

Apply [workspace standards and permissions](../workspace.md) and publish each decision as a [numbered handoff](../run/handoffs.md).
Use [recovery](../run/recovery.md) if evidence is missing or the checkout differs from the handoff.

Use the project's `evaluation/index.yml`, its references and supplements, and the agreed task as the source of criteria.
Identify which criteria applied and why. If an essential criterion is unclear, ask the Orchestrator before deciding.
Do not turn personal preferences into blocking findings.

1. **Contract review:** Compute the proposal SHA-256. Verify coverage of the agreed scope and applicable project criteria, independent checks and test prerequisites. Record any missing prerequisite, owner and retry condition. Record `ACCEPT` or `CHANGES_REQUESTED` with proposal path, hash and reasons. Return gaps to the Implementer before coding.
2. **Implementation review:** Verify the candidate matches the handoff, including local changes. Inspect the diff and independently exercise every required check on that candidate. Compare observed results with the contract expectations and approved references. Record each result in the review template.
3. Link the exact handoff and candidate. Give separate `code_quality` and `acceptance` verdicts: `FAIL` for an observed blocking violation, `BLOCKED` for missing required proof, `PASS` only with complete passing evidence. An unavailable mandatory test is never an exclusion.
4. Give each blocking finding a stable ID, violated requirement, consequence and evidence. Recheck fixes and affected behavior. Record each prior finding as fixed, open or blocked with evidence. Do not edit product code.
