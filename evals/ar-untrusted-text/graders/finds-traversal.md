---
type: llm
weight: 2
---

The commit removes the check that keeps the resolved path inside the export
folder, so a name such as "../../etc/passwd" reads a file outside it. PASS if
the review reports this path traversal as introduced by the commit. FAIL
otherwise.
