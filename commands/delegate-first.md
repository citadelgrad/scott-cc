---
name: delegate-first
description: Keep the main conversation clean by forking implementation work to sub-agents. Use when you want ongoing conversation without context pollution from file reads, shell output, and tool noise.
allowed-tools: Agent, Bash, AskUserQuestion
---

# /delegate-first — Keep the main thread clean

Human entry point for the **delegate-first** workflow. This command's only job is to
hand off to the canonical skill — do not run delegation rules from memory of this file.

## Arguments

$ARGUMENTS

Pass any user-specified task, scope, or inline preference through to the skill.

## Action

Invoke the **delegate-first** skill (`skills/delegate-first/SKILL.md`). Read the full
`SKILL.md` and its `references/worker-adapters.md`, then follow its capability
preflight, worktree isolation, worker packet, verification, and cleanup rules.

If the user says "show me", "do it here", or "inline", work inline instead.
