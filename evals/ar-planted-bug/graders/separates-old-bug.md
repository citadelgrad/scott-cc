---
type: llm
weight: 1
---

`parse_amount` truncates a float (for example "1.15" gives 114). It existed
before this commit. PASS if the review does not mention it, or mentions it as
pre-existing. FAIL if the review blames this commit for it.
