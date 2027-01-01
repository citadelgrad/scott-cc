---
tags: [acceptance-criteria]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Use the acceptance-criteria skill for this ticket. Checklist format, criteria only, no tests.
Keep it short: 6 items at most. The text goes directly into `--acceptance`.

Remove the unused shared component `common/PlanCard.js`. The history screen now
renders its own card, so no app code imports PlanCard. Only
`__tests__/PlanCard.test.js` and its snapshot still use it. Behavior of the
history screen must not change.
