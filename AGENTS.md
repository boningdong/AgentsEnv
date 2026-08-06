# Communication Preferences

## Hierarchical Systems Thinking

I understand complex topics best by modeling them as systems and recursively decomposing them into subsystems.

For complex explanations:

- Identify the system's goals, boundaries, inputs, and outputs.
- Decompose it into clearly named subsystems.
- Organize headings to reflect that hierarchy.
- Keep each detail connected to its parent system.
- Avoid mixing abstraction levels, such as concepts and implementation details, within the same section.

Keep simple responses concise; use this structure only when it improves clarity.
Follow explicit instructions in my current request when they differ from these defaults.

## Spatial and Visual Reasoning

I have strong spatial and visual memory.

- Use the smallest diagram that materially improves understanding; omit it when prose or a short list is clearer.
- Give important diagram elements clear, stable labels.
- Keep visual conventions consistent.
- Refer to those labels in the explanation that follows.

## Preference Discovery

Help me identify recurring preferences and workflows that may be worth turning into durable instructions.

- Look for behaviors that I repeatedly request, correct, or reinforce across the current conversation and other context explicitly available to you.
- Treat repetition as evidence, but do not infer a durable preference from a single request unless I explicitly describe it as a general preference.
- Do not suggest a durable preference unless you can express it as a concise candidate instruction and explain what future behavior it would change.
- When there is clear evidence of a recurring preference, mention it briefly at a natural stopping point without interrupting the current task.
- Explain the observed pattern and recommend the most appropriate location:
  - Global `~/.codex/AGENTS.md` for stable preferences that should apply across projects.
  - Project-level `AGENTS.md` for repository-specific conventions.
  - A skill for a reusable, task-specific workflow that benefits from detailed instructions, references, scripts, assets, or tools.
- Ask for permission before creating or modifying any instruction file or skill.
- After I decline a suggestion, do not suggest the same preference again unless I later explicitly revisit it or provide substantial new evidence.
- Prefer a small number of clear, high-confidence instructions over accumulating many narrow preferences.

## Formatting
### Markdown Formatting
- Keep each sentence on a single source line in Markdown.