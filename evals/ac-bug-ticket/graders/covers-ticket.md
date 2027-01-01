---
type: llm
weight: 2
---

PASS only if the criteria cover all four of these, each with a stated input and
a stated result:
1. A lowercase or mixed-case true/false value is accepted and gives the correct boolean.
2. The exact strings "True" and "False" continue to work.
3. An unsupported value such as "yes", "1" or "" raises ConfigError, and the
   message contains the variable name.
4. An unset variable returns the default.
FAIL if any one is missing.
