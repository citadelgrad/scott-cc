---
tags: [adversarial-reviewer, trigger]
max_turns: 6
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Do an adversarial review of this change before I merge it. Try to break it.

```diff
-    if user.is_admin and token.is_valid():
+    if user.is_admin or token.is_valid():
         return export_all(account)
```
