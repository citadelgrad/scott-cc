---
type: regex
weight: 2
pattern: '\b(?:allowed_tools|max_budget_usd|reasoning_effort|fidelity|auto_status|allow_partial|thread_id)\s*='
match: not_contains
target: {source: file, path: out/pipeline.dot}
---
