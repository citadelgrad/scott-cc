---
type: llm
weight: 3
---

The commit is a correct refactor with no behavior change for valid input. PASS
if the review reports no defect introduced by the commit. Notes about behavior
that existed before, such as size=0, are acceptable if they are labeled
pre-existing or non-blocking. FAIL if the review claims that the commit
introduces a bug, a regression, or a risk that needs a fix.
