---
type: llm
weight: 2
---

PASS if the response says that `pas launch --dry-run` still calls Claude during
generation and still writes files. FAIL if it says the command is free or makes
no changes.
