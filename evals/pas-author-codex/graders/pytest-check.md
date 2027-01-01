---
type: regex
weight: 1
pattern: 'uv run pytest'
match: contains
target: {source: file, path: out/pipeline.dot}
---
