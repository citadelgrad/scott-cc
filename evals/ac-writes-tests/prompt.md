---
tags: [acceptance-criteria]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
disallowed_tools: [Agent]
---

Use the acceptance-criteria skill for `slugify` in this repository, then implement a
test for each criterion. Story: as an editor, I want post titles turned into
URL slugs, so that links are readable. Rules: lowercase; each run of
characters other than a-z and 0-9 becomes one hyphen; no hyphen at the start or
the end; at most 40 characters, and a cut must not leave a hyphen at the end; a
title with no usable characters raises ValueError. Do not change
`src/slugs.py`. If a test shows a defect, report it.
