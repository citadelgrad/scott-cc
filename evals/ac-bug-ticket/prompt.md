---
tags: [acceptance-criteria]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Use the acceptance-criteria skill to write the criteria for this bug ticket. I will paste them into the
ticket's acceptance field. There is no repository to look at.

Title: Lowercase boolean env var crashes the worker at startup

`get_bool_env(name, default)` accepts only the exact strings "True" and
"False". Production set `CACHE_TLS_REQUIRED=true`, so the function raised
`ConfigError` and every worker died at startup. The fix makes true/false
case-insensitive. Any other value (for example "yes", "1", or an empty string)
must still raise `ConfigError`, and the message must contain the variable name.
An unset variable returns `default`.
