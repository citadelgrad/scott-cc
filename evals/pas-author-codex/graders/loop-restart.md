---
type: regex
weight: 1
pattern: 'loop_restart\s*=\s*"?true'
match: contains
target: {source: file, path: out/pipeline.dot}
---
