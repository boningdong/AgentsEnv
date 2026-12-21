# Testing standards

## Choose checks by behavior

- Identify what a caller or user should observe and what would count as a failure.
  Use the smallest test that can reveal that failure.
- Test local rules in isolation and interactions at the boundary where components exchange data.
  Exercise the user-facing path when lower-level checks cannot establish the outcome.
- For a bug fix, reproduce the failure before changing the code when feasible.
  Add a regression test that distinguishes the broken behavior from the fix.

## Organize tests

- Group tests by the behavior they protect and name each case for its condition and expected outcome.
- Keep fixtures focused on the case and isolate mutable state so test order cannot change results.
- Check external contracts independently of the implementation.
  For example, assert the published error code directly so changing a production constant cannot silently change the expectation.

## Verify changes

- Run focused checks while working and the project's required formatting, analysis and test checks before handoff.
- Keep exceptions narrow and explain them beside the suppression or configuration.
- Distinguish passed, failed and skipped checks.
  When verification is blocked, record the reason and which behavior remains uncertain.
