# Codex

Use a separate subagent thread for each role when available.
Give each thread the same ticket checkout and record the thread ID with its role.
If a thread is unavailable, follow [recovery](../run/recovery.md) and the [session fallback](../run/workflow.md#start-sessions).
