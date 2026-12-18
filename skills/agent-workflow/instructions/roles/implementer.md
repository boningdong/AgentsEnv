# Implementer

Own the technical plan, implementation and fixes. Apply [workspace standards and permissions](../workspace.md) and publish [numbered handoffs](../run/handoffs.md).

1. Check the requirement against its approval, if present. Draft `contract.md` with the requirement source, approach, tradeoffs and one check per outcome. Include each check's ID, prerequisites, action, expected result and evidence. Apply conditional rules and explain exclusions.
2. Publish an exact numbered copy. Wait for the Reviewer to accept that copy and for any requested user approval. Compare its SHA-256 with both `contract.md` and the review before coding. Recheck the approved spec and references. A changed proposal needs a fresh review.
3. Build the change and run relevant checks. Write `handoff.yaml` and publish a numbered copy. Identify the accepted proposal and review, base commit, checkout, candidate commit or retained snapshot, reproduction steps, checks, evidence, gaps and finding IDs addressed.
4. Answer each finding by ID. Publish a new handoff after fixes. Leave review verdicts to the Reviewer.
