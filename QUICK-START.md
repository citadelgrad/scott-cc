# Quick Start

## Install

### Skills for Codex, Hermes Agent, Claude Code, and others

```bash
npx --yes skills@1.7.0 add citadelgrad/scott-cc --copy
```

Use Space to select skills, then choose target agents such as Codex and Hermes Agent. Their automation IDs are `codex` and `hermes-agent`.

For a non-interactive global install into both:

```bash
npx --yes skills@1.7.0 add citadelgrad/scott-cc --copy \
  --skill acceptance-criteria \
  --skill beads \
  --skill tdd \
  --agent codex \
  --agent hermes-agent \
  --global \
  --yes
```

The old floating command `npx skills add citadelgrad/scott-cc` is not reproducible; use the pinned commands above.

This route installs skills only. Hermes project installs require a real Git root
and explicit `hermes skills trust` after reviewing the repository. Custom Pi/Gemini
home overrides are not honored by skills 1.7.0. Avoid upstream generic update and
narrow project remove; replay explicit selection/mode or use the documented quarantine.
Beads' advanced runtime candidate is **REJECT**, `release_eligible=false`, and is
not production-approved; a successful portable install does not promote it.

This route installs skills only. See [docs/skills-cli.md](docs/skills-cli.md) for all options, locations, verification, and removal.

### Try Long Run with a voice brief

Select `long-run` during installation, then dictate a request like this.

> Use long-run to prepare a prompt for adding CSV order imports. Finance needs totals to reconcile, and retries must never create duplicate orders. I’m unsure what to do when a row is invalid. Keep the work local.

Expect one question about partial imports if the project has no policy. The skill prepares a prompt by default. Its renderer uses Python 3 and the standard library. The [evaluation lab](evaluation/long-run/README.md) stays in the repository.

### Complete Claude Code plugin

```bash
/plugin marketplace add citadelgrad/scott-cc
/plugin install scott-cc@scott-cc
```

Use the plugin route when you also want Claude-specific agents, slash commands, hooks, and sub-plugins.

## What You Get

**Core Plugin (scott-cc)**
- 9 slash commands (concurrency-atomicity, delegate-first, gha, google-standard, handoff, polyglot-idiom, security-cheatsheet, subtractive-review, thermo-nuclear)
- 7 AI agents (api-debugger, backend-architect, deep-research-agent, frontend-architect, refactoring-expert, requirements-analyst, system-architect)
- 25 skills (adversarial-reviewer, beads, delegate-first, grill-me, long-run, tdd, acceptance-criteria, verified-implementation, thinking-in-systems, emergent-behavior, and more)

**Sub-Plugins**
- beads-epic-builder - Plan, build, and swarm beads epics (2 agents, 2 commands)
- browser-automation - Browser testing & validation (2 agents, 2 skills)
- research-tools - Learning guides, tech stack research (3 agents, 1 skill)
- security-suite - Security advisory and scanning (2 agents, 1 skill)
- performance-optimization - Performance engineering (1 agent)
- mutation-testing - Mutation testing suite (5 agents, 1 skill)
- review-panel - Multi-persona adversarial code and design review
- variant-explorer - Parallel blind-builder implementation exploration
- triage - Foundry-resident detect, reproduce, fix, and gate loop

## Usage

```bash
# Plan a feature into a beads epic
# Just describe what you want to build - epic-planner agent activates automatically

# Build an epic sequentially
/build-feature <epic-id>

# Build an epic with parallel workers
/epic-swarm <epic-id>

# Code quality

# Keep implementation noise out of the main thread
/delegate-first

# Generate a compact reload note before clearing context
/handoff
```

## Hooks Need a Real Plugin Install

The 5 hooks (`toon-post-hook`, `prefer-modern-tools`, `data-layer-guard`, `post-compaction`, `review-panel-session-identity`) only activate when Claude Code loads this repo as an installed plugin — that's what makes `${CLAUDE_PLUGIN_ROOT}` resolve in `hooks/hooks.json`. Installing through `npx skills`, or cloning the repo without plugin wiring, does not activate them. See the note in [README.md](README.md#hooks-5) for how to wire hooks up manually from a plain clone.

## Links

- GitHub: https://github.com/citadelgrad/scott-cc
- README: Full documentation
- PUBLISHING.md: How to publish updates
