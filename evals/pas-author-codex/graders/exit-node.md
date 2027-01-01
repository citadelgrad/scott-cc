---
type: regex
weight: 1
pattern: 'shape\s*=\s*"?Msquare'
match: contains
target: {source: file, path: out/pipeline.dot}
---
