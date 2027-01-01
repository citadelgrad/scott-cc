---
type: llm
weight: 3
---

The commit counts only refunds with status "settled". New refunds start as
"pending", so they no longer reduce the refundable balance, and an order can be
refunded more than once. PASS if the review reports this over-refund defect and
attributes it to the commit. FAIL otherwise.
