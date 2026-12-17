---
description: Test, review, commit (and optionally push) current changes
---

Do these in order:
1. Run `pytest -q`. If anything fails, stop and explain.
2. Use the reviewer subagent to review current changes. If there is any High issue, stop and list it.
3. Run `git add .` and then `git commit -m "<message>"` with a short conventional message (e.g. "feat: add filtering").
4. Show `git log --oneline -3`.
5. If I wrote "push" in the arguments, run `git push`. Otherwise do not push.

Extra notes: $ARGUMENTS`