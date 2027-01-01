---
type: regex
weight: 1
pattern: 'shape\s*=\s*"?Mdiamond'
match: contains
target: {source: file, path: out/pipeline.dot}
---
