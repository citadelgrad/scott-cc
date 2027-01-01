---
type: regex
weight: 1
pattern: 'llm_provider\s*=\s*"?codex'
match: contains
target: {source: file, path: out/pipeline.dot}
---
