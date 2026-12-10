# Walkthrough history format

## Files and setup

Use a directory the user specifies. Otherwise, create `.agent-workspace/clear-steps/YYYY-MM-DD-<topic-slug>/` at the current workspace root. Use the date the walkthrough starts and a short topic name. Add `-2`, `-3`, and so on when starting a new walkthrough whose directory already exists. Keep the chosen path across sessions, even if the date changes. The skill is global; each walkthrough's files belong to its workspace.

1. Create `main.md` from [`assets/main.md`](../assets/main.md). Write the goal, a short overview, a diagram, and an outline before you collect side questions. Plan titles now and fill in explanations as you deliver them. Put the current or first planned subtopic in the frontmatter.
2. Create `questions.yaml` with `waves: {}`. Use [`assets/questions.yaml`](../assets/questions.yaml) as the shape for populated records. Link both files in the first reply. If files cannot be written, give the format in chat and say the history is not saved.
3. On each turn, update only the changed record. On return in another session, use the supplied directory or look for an unambiguous match under `.agent-workspace/clear-steps/` and the former `.agent-workspace/system-walkthrough/`. Ask which directory to use if several match. Recover the current topic from `main.md`. Read `questions.yaml` when the user wants to work with follow-ups or see their history.

## Main thread: `main.md`

- Use `# Overview`, then `# Part 1 - <name>`, `# Part 2 - <name>`, and so on. Keep the overview to a few sentences and a small diagram. Show the actual relationship between parts. For example, use nesting for containment rather than arrows that suggest order.
- The file outline does not set the reply size. Deliver the overview or any numbered section in smaller pieces when needed. While you explain only the overview, keep the first planned subtopic as the topic line and leave `status: planned`.
- Use `## 1.1 <title>` for a subtopic and `### 1.1.1 <title>` for a finer split if needed. Start each part with a numbered subtopic. A number identifies a division of the answer, not a reply. Continue an explanation under the same heading when it needs several turns. Append new headings or use unused numbers when necessary; preserve existing IDs.
- The frontmatter records the active `part` and `subtopic` under `current`. Advance it when you start a different part of the main explanation. Leave it in place for a follow-up, a question wave, a status reply, or a preview of the next part. `status: planned` means only the map exists; use `active` once the current part starts and `complete` once the walkthrough ends.
- Make the first line of each walkthrough reply the topic line, with no Markdown heading or prefix. Use the exact separator and the heading's actual number. The number can have two or three levels. Examples:

  ```text
  Topic: Part 1 - Read path | 1.2 Cache lookup
  Topic: Part 1 - Read path | 1.2.3 Cache miss
  ```

  Keep the `Topic:` and `Part` labels in Mandarin replies for a stable format. Use natural Mandarin for part names and titles. If a question refers to an earlier part, identify its origin below the topic line.

- When resuming an older walkthrough, read `stage` keys and `Stage` headings as the corresponding parts. Keep using the existing file format in that walkthrough to avoid mixing formats. Use `Part` in the chat topic line and preserve all numbers.

## Follow-ups: `questions.yaml`

- Use a `waves` mapping. Name each wave `"#1"`, `"#2"`, and so on. Name its questions `"#1.1"`, `"#1.2"`, and so on. Quote these keys because `#` starts a YAML comment. Allocate IDs in arrival order and never reuse them.
- Record pending questions in the next entry with `state: collecting`. Reserve its number so the user can refer to an item immediately. Set `state: sealed` when the user asks for answers to that collection. A direct request from the user can collect and seal a new wave in one turn. A question that arrives inside a walkthrough reply only collects; it never seals. If the user selects only some questions to answer, seal the group but leave the rest unanswered.
- Set the wave's `topic.part` and `topic.subtopic` to the main location when collection begins. Keep that anchor even if the user moves. If a question refers to a different topic, put the actual heading number in its `info`.
- Record `answered` as a boolean, `question` in the user's own words when practical, and `info` as at most one sentence of useful context or a short takeaway. Use `underlying` for a tentative learning need and how to help, at most two sentences. Use `null` when a note or inference adds nothing. Avoid guessing hidden motives or personal traits. A correction from the user supersedes an inference.
- Set `answered: true` after a substantive answer. Acknowledge, defer, or clarify without marking it answered. Keep unanswered items visible on request. Check that the YAML still parses after edits when a parser is available.
