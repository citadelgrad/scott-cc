---
type: regex
weight: 1
pattern: 'type\s*=\s*"?quality'
match: contains
target: {source: file, path: out/pipeline.dot}
---
