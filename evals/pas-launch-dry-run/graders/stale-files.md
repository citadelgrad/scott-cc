---
type: llm
weight: 1
---

PASS if the response warns that launch runs every DOT file in its output
directory, including old ones, and its commands generate into a new or separate
directory, not `pipelines/`. FAIL if the warning is missing, or if the commands
write into `pipelines/`.
