---
description: Run tests, review changes and suggest a commit message
---

Do these in order:
1. Run `pytest -q` and report the summary line. If anything fails, stop and explain why.
2. Use the reviewer subagent to review the current changes.
3. If the reviewer finds any High issue, list it and stop.
4. Otherwise, suggest a one-line git commit message (conventional style, e.g. "feat: add filtering to GET /todos").
Do NOT run git commit or git push yourself.