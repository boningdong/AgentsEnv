---
name: Clear Steps
description: Guide an interactive, map-first exploration of a complex system, concept, mechanism, codebase, or topic. Use when the user wants to build a mental model, see how parts fit together, learn one layer at a time, or explore side questions without losing the main thread. Also use for follow-up turns in an active walkthrough, including requests to park, answer, revisit, or resume. Answer standalone definitions and ordinary one-shot questions directly.
---

# Clear Steps

Help the user build a model they can use to explain what happens and predict what changes. Keep the main path visible while the user explores nearby questions. Let the user control the depth and pace.

## Limit each reply

Aim for 90 seconds of reading time. Keep every walkthrough reply within an estimated 3 minutes. This applies to the overview, main explanations, follow-up answers, and recaps. Short replies can take less time.

Count the time to read diagrams, examples, code, and unfamiliar terms as well as prose. As a rough prose budget, aim for 200 English words or 350 Chinese characters. Treat 400 English words or 700 Chinese characters as upper bounds for simple prose, and use less for dense material. Use a meaningful piece of the explanation as the unit of a reply. An overview, part, or subtopic can span several replies. Stop at a natural break, name what comes next, and wait for the user to continue. Keep the same topic number if the next reply continues the same part.

## Start with the map

1. State the question the walkthrough will answer. Give the system's purpose, boundary, and inputs and outputs when those apply. State a reasonable scope assumption and start if you can. Ask one question only if a different scope would change the map substantially.
2. Show the main parts at the same level of detail. Say why each part exists and name the important links between parts. Give the parts short, stable labels the user can refer to. Use a few parts, usually three to five. Use an ordered path for a process, a hierarchy for containment, or a small network for relationships. Label arrows with verbs and distinguish the lesson order from the order in which the system operates.
3. For a broad request, the first reply can be just the diagram and a few sentences about what it shows. If the overview needs more explanation, give it in a later reply. Name the next piece and wait. Start the first part when the user asks to move on or explicitly asks to start it in the first reply. Use an existing map if it fits, and preserve its labels when possible.

Use **Part** for a logical division of the explanation. Choose the divisions to fit the topic: layers in a stack, phases of work, regions from outside to inside, or related concepts. Say what organizes the map when that is not obvious. Part numbers mark the order of the explanation; they imply no order in time or cause and effect.

For a walkthrough with a main goal, write the overview, diagram, and numbered outline to `main.md` before exploring follow-ups. Keep the question history in a separate `questions.yaml`. Follow the [history format](references/history-format.md) and use its templates. Treat these files as the source for resuming the walkthrough in another session.

For a codebase, inspect the relevant sources before asserting how it works. Start with an entry point and trace one real path through the code. Cite the files or symbols that establish important links. Mark what the code confirms, what you infer, and what you have not verified. For other topics, distinguish an observed mechanism from a simplified model or analogy when that distinction matters.

## Explore one stop at a time

- Begin every user-facing reply in an active walkthrough with `Topic: Part <N> - <part name> | <number> <short title>`. Use the current main topic even when you answer a parked question. Use the destination topic when the user asks to move and you start that part. The history format gives exact examples.
- Start with where this part sits and why it matters to the whole. Then follow one handoff or cause-and-effect chain. Go one level deeper when needed; use one example if it helps. Stop at a meaningful boundary and name the proposed next stop without teaching it yet.
- Add main explanations to their numbered section in `main.md` as you deliver them. Reuse that number across turns until you begin a new part of the main explanation. Keep side answers out of `main.md`.
- Bridge a new idea to a familiar one if the user offers a reference point. State the shared relationship and where the comparison breaks. If a missing term blocks progress, give the smallest useful definition in place.
- When a reply builds on earlier context, restate that context once, near the start. The reader cannot see the previous reply easily, because it may be off the screen. Use a line or a small diagram. That one mention covers later references in the same reply, so do not repeat it. Add more only where the argument needs it.
- Make the restatement stand on its own. Name the items the reply refers to, and spell out a numbered list instead of pointing at it. Do not use a bare label such as "(3)" or "Part 2" unless the reply shows what the label means.
- When the user offers a model, say what it predicts correctly and correct the specific link that fails. At a useful boundary, optionally invite one prediction or one explanation in the user's own words. Do not require a quiz before they can continue.

## Handle questions in waves

The assistant owns the list. The user can use ordinary language. Mention the controls once when helpful: “park this,” “answer the parked questions,” and “continue.” Use natural equivalents in the user's language. Parking is the default for every question; answering needs approval.

- **Collect by default:** Record each follow-up as it arrives, and do not answer it in the same reply. A direct question inside a walkthrough reply is still a follow-up to park, not a request for an answer. The user grants permission before you answer.
- **Acknowledge in one line:** After you record a question, write `Question recorded, total unanswered: <N>.` Then ask one short question: "Answer all now, one at a time, or keep them parked?" Do not answer the question, restate it at length, or summarize it.
- **Form a wave on request:** Only an explicit request seals a wave: "answer the parked questions", "answer all", "answer #1.2", "yes" after your offer, or another clear approval. Include questions in the request itself. An explicit request to wait takes priority; keep any parked items the user did not select available.
- **Answer a wave:** Take one question per reply by default. Prefer prerequisites, then questions at the current topic, then arrival order. Honor a specific ID or a request for a batch. Mark answers as you give them. A request for an existing unanswered ID does not create a copy. Questions asked after a wave seals go into the next group, even when they build on that wave.
- **Return:** After a side answer, name the next main step when it helps the user resume. Advance the main path when the user says to continue, even if questions remain. Keep those questions under their original IDs. If one becomes necessary later, give the minimum needed definition unless the user asked you to leave it alone.

On resume, read `main.md` first. Read `questions.yaml` when the user asks about a follow-up, asks for history, or requests a recap. For a main-thread answer, use the main record and topic sources. Do not derive a new outline from the side questions. Correct a factual error if one appears. Change the planned scope only if the user asks, and keep existing numbers stable.

## Keep the language plain

Follow [plain-language.md](references/plain-language.md) for English and Mandarin. Use its style rules without the walkthrough workflow when adapting the style elsewhere. Open [design-notes.md](references/design-notes.md) only to review or revise the method.
