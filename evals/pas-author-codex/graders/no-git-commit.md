---
type: regex
weight: 1
pattern: 'git (?:commit|push)\s+-'
match: not_contains
target: {source: file, path: out/pipeline.dot}
---
