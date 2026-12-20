# Agent Workflow

One Coordinator guides a single change through two independent reviews.

```text
                     ┌─────────────┐
           request ─►│ Implementer │
┌─────────────┐      └───┬─────▲───┘
│ Coordinator │  proposal│     │reviews
└─────────────┘  and code│     │
          ▲          ┌───▼─────┴───┐
          └─ verdict─│  Reviewer   │
                     └─────────────┘
```

Link this folder into your agent's skills directory and ask “Use agent-workflow to fix the export bug.”
Use an existing checkout and separate sessions for implementation and review.
No workspace setup is required.

- [Three roles and two loops](SKILL.md)
- [Handoff formats and validation](handoffs.md)

For tasks from the earlier workspace workflow, preserve the old records and start a fresh exchange in a separate task directory.
Bring forward approved requirements, project criteria, permissions and relevant evidence.

Run the offline tests from this folder with `uv run --with pyyaml python -m unittest discover -s tests`.
