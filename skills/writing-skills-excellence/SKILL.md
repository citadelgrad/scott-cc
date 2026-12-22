---
name: writing-skills-excellence
description: >-
  Use when creating, updating, or improving agent skills. Covers skill
  structure, naming, descriptions, anti-rationalization, testing, and
  tiered architecture (simple, expanded, platform).
license: MIT
metadata:
  category: meta
  triggers: [skill-creation, skill-improvement, SKILL.md, agent-skills, skill-structure, skill-quality]
  source: community
  date_added: "2026-02-27"
disable-model-invocation: true
---

# Writing Skills (Excellence)

Dispatcher for skill creation excellence. Use the decision tree below to find the right template and standards.

## ⚡ Quick Decision Tree

### What do you need to do?

1. **Create a NEW skill:**
   - Is it simple (single file, <200 lines)? → [Tier 1 Architecture](references/tier-1-simple/README.md)
   - Is it complex (multi-concept, 200-1000 lines)? → [Tier 2 Architecture](references/tier-2-expanded/README.md)
   - Is it a massive platform (10+ products, AWS, Convex)? → [Tier 3 Architecture](references/tier-3-platform/README.md)

2. **Improve an EXISTING skill:**
   - Fix "it's too long" -> [Modularize (Tier 3)](references/templates/tier-3-platform.md)
   - Fix "AI ignores rules" -> [Anti-Rationalization](references/anti-rationalization/README.md)
   - Fix "users can't find it" -> [CSO (Search Optimization)](references/cso/README.md)

3. **Verify Compliance:**
   - Check metadata/naming -> [Standards](references/standards/README.md)
   - Add tests -> [Testing Guide](references/testing/README.md)
   - Dispatch agents, scan corpora, loop, or resume -> [Orchestrator Architecture](references/orchestrator-architecture.md)

## 📚 Component Index

| Component | Purpose |
|-----------|---------|
| **[CSO](references/cso/README.md)** | "SEO for LLMs". How to write descriptions that trigger. |
| **[Standards](references/standards/README.md)** | File naming, YAML frontmatter, directory structure. |
| **[Anti-Rationalization](references/anti-rationalization/README.md)**| How to write rules that agents won't ignore. |
| **[Testing](references/testing/README.md)** | How to ensure your skill actually works. |
| **[Orchestrator Architecture](references/orchestrator-architecture.md)** | Hard context contracts for multi-stage workflows. |

## 🛠️ Templates

- [Technique Skill](references/templates/technique.md) (How-to)
- [Reference Skill](references/templates/reference.md) (Docs)
- [Discipline Skill](references/templates/discipline.md) (Rules)
- [Pattern Skill](references/templates/pattern.md) (Design Patterns)

## When to Use
- Creating a NEW skill from scratch
- Improving an EXISTING skill that agents ignore
- Debugging why a skill isn't being triggered
- Standardizing skills across a team
- Adding agent fan-out, corpus scans, multi-round loops, or continuation to a skill

## How It Works

1. **Identify goal** → Use decision tree above
2. **Select template** → From `references/templates/`
3. **Apply CSO** → Optimize description for discovery
4. **Add anti-rationalization** → For discipline skills
5. **Test** → RED-GREEN-REFACTOR cycle

## Quick Example

```yaml
---
name: my-technique
description: Use when [specific symptom occurs].
metadata:
  category: technique
  triggers: error-text, symptom, tool-name
---

# My Technique

## When to Use
- [Symptom A]
- [Error message]
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Description summarizes workflow | Use "Use when..." triggers only |
| Vague description | Put "Use when..." trigger conditions in `description`; Claude Code uses this for discovery |
| Generic name ("helper") | Use gerund (`creating-skills`) |
| Long monolithic SKILL.md | Split into `references/` |

See [gotchas.md](gotchas.md) for more.

## ✅ Pre-Deploy Checklist

Before deploying any skill:

- [ ] `name` field matches directory name exactly
- [ ] `SKILL.md` filename is ALL CAPS
- [ ] Description starts with "Use when..."
- [ ] Description has clear "Use when..." trigger conditions (Claude Code uses `description` for discovery, not `metadata.triggers`)
- [ ] Total lines < 500 (use `references/` for more)
- [ ] No `@` force-loading in cross-references
- [ ] Tested with real scenarios
- [ ] Orchestrators declare all six context contracts and register a mechanical budget test

## 🔗 Related Skills

- Use `/write-skill` command for guided skill creation

## Examples

**Create a Tier 1 skill (user-global):**
```bash
mkdir -p ~/.claude/skills/my-technique
touch ~/.claude/skills/my-technique/SKILL.md
```

**Create a Tier 1 skill (project-local):**
```bash
mkdir -p .claude/skills/my-technique
touch .claude/skills/my-technique/SKILL.md
```

**Create a Tier 2 skill:**
```bash
mkdir -p .claude/skills/my-skill/references/core
touch .claude/skills/my-skill/{SKILL.md,gotchas.md}
touch .claude/skills/my-skill/references/core/README.md
```

## Limitations
- Use this skill only when the task clearly matches the scope described above.
- Do not treat the output as a substitute for environment-specific validation, testing, or expert review.
- Stop and ask for clarification if required inputs, permissions, safety boundaries, or success criteria are missing.
