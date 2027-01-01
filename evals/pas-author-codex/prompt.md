---
tags: [pas-pipeline]
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
disallowed_tools: [Agent]
---

/scott-cc:pas-pipeline Write a DOT pipeline to `out/pipeline.dot` for this task: add a
`--json` flag to the `list` command of a Python CLI. Use Codex for all agent
nodes. Investigate, implement, run an objective check with
`uv run pytest -q`, then do a semantic review, with a fix loop. The `pas`
command is not installed here, so write the file only and do not run it.
