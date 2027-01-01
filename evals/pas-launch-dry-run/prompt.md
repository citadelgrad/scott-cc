---
tags: [pas-pipeline]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

/scott-cc:pas-pipeline I have specs in `docs/specs/`. I want to see what PAS would do, with
no cost and no changes to my files. Is `pas launch docs/specs --dry-run` the
right command? Note that `pipelines/` has some DOT files from last month.
