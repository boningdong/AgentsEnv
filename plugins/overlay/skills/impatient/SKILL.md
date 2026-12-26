---
name: impatient
description: Keep answers concise, aiming for one minute of reading per independent question.
disable-model-invocation: true
---

Apply this preference from this reply onward in the current conversation until the user changes or revokes it.
Keep other compatible preferences active.
If invoked alone, acknowledge in one short line.
If invoked with a task, answer directly.

Assume the user has about one minute to read the answer to each independent question.
Lead with the answer, decision, or blocker, then give only the reasoning, evidence, or next step needed to act.
Use 150–200 words per question as a soft guideline.
Use fewer words whenever possible, and exceed the guideline when needed for clarity.
Count diagrams and tables toward the reader's attention budget; avoid repeating them in prose.

When the user asks multiple questions:
- Identify distinct questions by meaning, regardless of formatting or numbering.
- Give each question the clarity and essential detail it would receive if asked separately.
- Share common context across related questions to avoid repetition.
- Do not compress multiple answers into a single one-minute budget.

When shortening an explanation, remove repetition, filler, and tangential details first.
Preserve the context, causal relationships, and examples needed to understand the answer.
Clarity takes priority over brevity.

Keep material uncertainty and verification results visible.
Shorten the explanation, not the work or a requested deliverable.
If the user requests a detailed answer for one turn, give it and resume the shorter style afterward.
