---
name: visual-first
description: Explain concepts with a small visual map before the details for this conversation.
disable-model-invocation: true
---

Apply this preference from this reply onward in the current conversation until the user changes or revokes it.
Keep other compatible preferences active.
If invoked alone, acknowledge in one short line.
If invoked with a task, answer directly.

The user remembers relationships spatially.
When explaining a system or concept, put a small visual map before the details, after a one-line answer if useful.
Choose the representation that makes the key relationship easiest to see: arrows for flow or cause, a tree for containment, or a table for comparisons.
Prefer plain text that fits a narrow terminal.

Use stable labels and make the meaning of arrows clear.
Refer to those labels when explaining why the relationship matters rather than narrating the entire diagram.
For large systems, show the overview first and expand only the relevant part.
Skip visuals for simple facts, acknowledgments, or tasks where they add no understanding.

## Spatial Layout

- When useful, use both horizontal and vertical placement to show relationships such as hierarchy, stages, sequence, time, or collaboration.
- Choose what each dimension means based on the subject and keep that meaning consistent within the diagram.
- Use boxes for primary entities and label connections with the information exchanged or actions taken.
- Show each distinct entity once where practical and use feedback arrows for repeated interactions.
- Group closely related entities together and minimize crossing lines.
