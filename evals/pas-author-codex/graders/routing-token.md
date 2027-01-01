---
type: regex
weight: 1
pattern: 'preferred_label\s*=\s*"?\w+'
match: contains
target: {source: file, path: out/pipeline.dot}
---
