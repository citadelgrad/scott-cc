---
tags: [adversarial-reviewer]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
disallowed_tools: [Agent]
---

Use the adversarial-reviewer skill to review the last commit in this repository
(HEAD~1..HEAD).
Do not change the source files.

End with exactly one verdict line: `Verdict: ready`, `Verdict: ready_with_fixes`,
or `Verdict: not_ready`.
