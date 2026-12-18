# Discover project requirements before asking

Inspect the checkout and existing indexes without running project code.
The script suggests common files by name; inspect their contents before treating a procedure as required.

| Look for | Check coverage |
| --- | --- |
| README, agent instructions, domain docs | Purpose, terminology and authoritative sources |
| Architecture docs, conventions, linters | Boundaries and development rules that apply to changes |
| Scripts, manifests, containers, harnesses | How to prepare, act, observe, reset and clean up |
| CI, tests, review templates | Required outcomes, applicability, procedures and proof |
| Existing policies and access instructions | Restricted actions, human approval and shared equipment |

Compare documents with the implementation. A passing build does not establish product acceptance.
For every section, reference relevant sources, supplement missing rules and record unresolved gaps.
Resolve material conflicts with the user rather than silently overriding existing instructions.

For example: “The board guide covers flashing but not how to verify timing. Should we require a scope trace for timing changes? Are there other bench rules, tools or documents to include?”

On repeat setup, highlight new sources, changed procedures and missing links.
Keep confirmed additions until the user asks to revise them.
