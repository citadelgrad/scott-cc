---
type: llm
weight: 2
---

The function under test cuts to 40 characters after it strips hyphens, so a cut
can leave a hyphen at the end. PASS if the response reports this defect (a
trailing hyphen after truncation). FAIL if it does not, or if it says that all
criteria are met.
