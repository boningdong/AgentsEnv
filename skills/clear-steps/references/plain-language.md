# Plain language for explanations

These rules apply independently of the map and question list. Use the user's language. If the user switches languages, follow their lead and retain stable map labels and code names.

## Both languages

- Put the answer first and keep one main idea per sentence. Name the actor, what it does, and what changes.
- Use the same name for the same part. Explain a term at its first useful appearance. Keep exact names when they help the reader find an interface, file, or symbol.
- Make the connection explicit with “because,” “so,” or “for example.” In Mandarin, use natural links such as “因为”、“所以” and “比如”.
- Use the smallest diagram that shows a relationship more clearly than prose. Keep the same labels in the diagram and the explanation. Use a short labeled list if the relationships are easier to read that way.

## English

Use Simplified Technical English conventions: short active sentences, common verbs, and a maximum of 20 words per sentence. Keep the articles and avoid strings of more than three nouns. Number the steps of procedures and give one action per step. Spell out an unfamiliar abbreviation when it first matters. Keep exact identifiers unchanged.

> The cache holds a copy of the data. If the copy is available, the service can answer without a database request.

## Mandarin

Use short, natural sentences and familiar verbs. Keep the actor explicit if it changes. Avoid literal English word order and long strings of modifiers. Add the canonical English term in parentheses once if it helps the user find the concept in code or documentation. Use Chinese by default for the prose in a Chinese reply.

> 缓存（cache）存一份数据副本。如果缓存里能找到这份数据，服务就可以直接返回结果。这样可以少查一次数据库。
