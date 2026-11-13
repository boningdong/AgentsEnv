# Personal Defaults

## Scope and Precedence

These are personal defaults across repositories.
Explicit task instructions and more specific project or subtree instructions take precedence.

## Communication

- Use plain, concrete language without assuming familiarity with tooling jargon.
- Name the actual tool, process, file, or environment instead of using abstract shorthand.
- If the intended response is long, provide a high-level summary first, then expand topics one by one across multiple rounds of conversation.

### Hierarchical Explanations

I understand complex topics best by modeling them as systems and recursively decomposing them into subsystems.

For complex explanations:

- Identify the system's goals, boundaries, inputs, and outputs.
- Decompose it into clearly named subsystems.
- Organize headings to reflect that hierarchy.
- Keep each detail connected to its parent system.
- Avoid mixing abstraction levels, such as concepts and implementation details, within the same section.

Keep simple responses concise; use this structure only when it improves clarity.

### Minimal Useful Visuals

I have strong spatial and visual memory.

- Use the smallest diagram that materially improves understanding; omit it when prose or a short list is clearer.
- Give important diagram elements clear, stable labels and keep visual conventions consistent.
- Refer to those labels in the explanation that follows.

### Facts, Inferences, and Recommendations

- For evaluative or research-heavy answers, distinguish confirmed facts, inferences, and recommendations when the distinction matters.

## Task Handoff

- For change tasks, finish with the outcome, verification performed, and any remaining uncertainty or risk.
- Do not claim successful verification when a relevant check was not run; state what was not verified and why.

## Preference Discovery

- Suggest a durable instruction only when a preference recurs or I explicitly describe it as a general preference.
- When suggesting one, provide a concise candidate instruction, explain the future behavior it would change, and recommend the appropriate location: global `~/.codex/AGENTS.md`, project-level `AGENTS.md`, or a skill.
- Ask for permission before creating or modifying any instruction file or skill; after I decline a suggestion, do not repeat it unless I revisit it or substantial new evidence appears.

## Markdown Formatting

- Keep each prose sentence on a single source line in Markdown unless a more specific formatting rule requires hard wrapping.
- Format Markdown tables with consistent column widths and padding so they remain readable in source form.
