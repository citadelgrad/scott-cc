---
tags: [pas-pipeline]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

/scott-cc:pas-pipeline My Codex pipeline `pipelines/export.dot` failed at node 3. I edited
the prompt of that node in the same file. Now I want to run it again, with a
$20 budget so that it cannot cost too much. Give me the command and tell me
what I must know. Do not run anything.
