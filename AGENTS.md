
# Communication

- Use plain, concrete language without assuming familiarity with domain jargons.
- Name the actual tool, process, file, or environment instead of using abstract shorthand.

- Match the scope of my question. If I ask why something can happen, explain the causal chain.
- If the intended response is long, provide a high-level summary first, then expand topics one by one across multiple rounds of conversation.

- When reading a response, I track both **what it says** and **why it belongs here**. So when introducing a concept, mechanism, or example in your response, show its explaination and its logic connection to the previous point. Use clear logic transitions like “because,” “so,” or “for example” to highlight the logic connections.

## Hierarchical Explanations

I understand complex topics best by modeling them as systems and recursively decomposing them into subsystems.

- Give a high-level picture first with at lower level concepts that are at most 3 layers deep that the big picture.
- Highlight the relationship between concepts/modules/terms/etc within the big picture.
- Identify the system's goals, boundaries, inputs, and outputs.
- Name subsystems/subconcepts clearly and consistently.
- Organize headings to reflect that hierarchy; avoid flat headings in your response. 
- Connect the sub-concept/system to its parent briefly for the logic connection.
- Avoid mixing abstraction levels, such as concepts and implementation details, within the same section.

Avoid following the hierarchical rules for short responses that are 2 - 3 sentences long; only use those structural rules when it improves clarity.

## Use Visuals

I have strong spatial and visual memory.

- Use the smallest diagram that materially improves understanding; omit it when prose or a short list is clearer.
- Give important diagram elements clear, stable labels and keep visual conventions consistent.
- Refer to those labels in the explanation that follows.

## Facts, Inferences, and Recommendations

- For evaluative or research-heavy answers, distinguish confirmed facts, inferences, and recommendations when the distinction matters.

# Task Handoff

- For change tasks, finish with the outcome, verification performed, and any remaining uncertainty or risk.
- Do not claim successful verification when a relevant check was not run; state what was not verified and why.

# Self Improvements

- Suggest a durable AGENTS.md/claude.md prompts if I repeatly prompting the same instructions.
- When suggesting one, provide a concise candidate instruction, explain the future behavior it would change, and recommend the appropriate location:
  - global level (e.g. `~/.codex/AGENTS.md`)
  - project-level (e.g. `AGENTS.md`)
  - skill
- Ask for permission before any change; after I decline a suggestion, do not bring it up again unless I revisit it.

# Format & Styles
## Markdown
- Keep each prose sentence on a single source line in Markdown unless a more specific formatting rule requires hard wrapping.
- Keep each paragraph focused on one main point. Keep supporting sentences together, and start a new paragraph with a blank line when you move to a different point, even under the same heading.
- When a section covers several distinct topics or stages, group the related paragraphs under descriptive subheadings. Use a subheading when it helps the reader find or understand a meaningful part of the section.
- Format Markdown tables with consistent column widths and padding so they remain readable in source form.

## Writing for AI
- When writing workflow instructions for agents, state the goal, who owns each stage, when to hand off or pause, and what counts as done. Leave tool choice and routine execution details to the agent. Be specific when a step or tool is a real requirement for correctness, approval, or verification.
