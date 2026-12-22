---
name: reck-factory
description: >-
  Use when provisioning a new task, checking task status, or setting up recurring
  automation in the Reck software factory. Manages repo registration, AI tasks
  in containers, scheduled background pipelines, and monitoring.
license: MIT
metadata:
  category: reference
  triggers: [reck, reckoner, reck-task, reck-add, reck-schedule, software-factory, container-tasks, repo-registration, background-pipeline, reck-doctor]
disable-model-invocation: true
---

# Reck Software Factory

Operates `reck` (Reckoner) — a software factory that wraps `pas`. It manages repos, provisions containers, runs PAS pipelines, and collects results. Version: 0.2.0.

**Architecture:** Reckoner is the factory layer. It never invokes Claude directly — all task execution routes through PAS. Foundry sits above as the platform quality layer (gates, schedules, CI-style profiles).

## Prerequisites & Known Limitations

- **Required:** `reck` CLI tool (version 0.2.0 or compatible)
  - Verify installation: `reck --version`
  - If not installed, consult your project's setup documentation or contact your platform team
- **Required:** Container runtime available (Docker or Podman)
  - Verify: `docker info` or `podman info`
- **Required:** Network access for repo cloning and task execution

### Intent and pipeline contract

Every `reck task` requires exactly one intent source: `--prompt`, `--spec`, or
`--epic`. `--prd` is optional and valid only with `--spec`. Reckoner derives a
PAS pipeline from that intent unless `--pipeline <file>` overrides derivation.
`--pipeline` is therefore an escape hatch, not a replacement for the required
intent source.

## When to Use
- Running an AI-driven task against a registered repo (`reck task`)
- Registering or managing repos in the factory
- Setting up or troubleshooting scheduled background pipelines
- Checking task status or retrieving logs
- Diagnosing system health issues

---

## Step 1: Identify the Operation

| Goal | Command |
|---|---|
| Initialize Reckoner | `reck init` |
| Register a repo | `reck add <repo-url>` |
| List registered repos | `reck list` |
| Run a task | `reck task <repo> --prompt "<work>"` |
| Set repo working directory | `reck repo set-working-dir <repo> <path>` |
| Check task status | `reck status` |
| View task logs | `reck logs <task-id>` |
| Sync repo to latest | `reck sync <repo>` |
| Remove a repo | `reck remove <repo>` |
| Run linters | `reck lint <repo>` |
| Manage schedules | `reck schedule add/list/remove/run` |
| Start observability infra | `reck infra` |
| Open dashboard | `reck observe` |
| Check system health | `reck doctor` |
| Show configuration | `reck config` |

---

## Step 2: Running a Task

`reck task` is the primary command. It handles container provisioning, PAS pipeline execution, and result collection.

```bash
# One-off prompt — pipeline is derived automatically
reck task my-repo --prompt "Fix the auth bug"
```

### Intent sources

Choose exactly one:

```bash
reck task my-repo --prompt "Fix the auth bug"
reck task my-repo --spec path/to/spec.md
reck task my-repo --spec path/to/spec.md --prd path/to/prd.md
reck task my-repo --epic beads-123
```

Prompt intent runs `pas plan --spec --from-prompt` then `pas generate`; spec
intent runs `pas generate`; epic intent runs `pas scaffold`.

### Other flags

```bash
# Skip PR creation, just collect logs
reck task my-repo --prompt "Audit N+1 queries" --no-pr

# Override auto-derivation with a pre-built pipeline; intent is still required
reck task my-repo --prompt "Fix the login bug" --pipeline my.dot
```

**Always use `--no-pr` for exploratory or debugging tasks** where you want to review results before committing to a PR.

### What happens under the hood

1. Resolves the intent into a PAS pipeline, unless `--pipeline` overrides it
2. Provisions an isolated worktree and container for the repo
3. Runs the PAS pipeline inside the container
4. Runs format, lint, and type checks, with bounded automatic remediation
5. Collects results and creates a PR by default
6. After a successful PR, automatically fires `foundry run post-feature` (see §5)

---

## Step 3: Repo Lifecycle

### Register a new repo

```bash
reck add https://github.com/org/repo
```

Reck clones the repo as a bare treeless clone (fast, low disk). The repo name used in subsequent commands is derived from the URL (the final path segment without `.git`).

`reck add` nudges you to set a `working_dir` but does not require it. Set it at any time:

```bash
reck repo set-working-dir my-repo /local/path/to/checkout
```

When `working_dir` is set, Reckoner checks out the PR branch there after successful PR creation so you can review or test immediately.

### Keep repos current

```bash
reck sync my-repo      # fetch latest from remote
```

Reck does not auto-sync before tasks. Run `reck sync` manually or add it to a schedule before recurring tasks that need fresh code.

### Remove a repo

```bash
reck remove my-repo
```

Removes the registration and cloned data. Does not affect the remote.

---

## Step 4: Scheduled Pipelines

Use `reck schedule` for recurring automation. This is the correct interface for background pipelines — do NOT use crontab, launchd plists, or CCR routines.

```bash
# Add a schedule
reck schedule add --name nightly-cleanup --repo my-repo \
  --pipeline pipelines/cleanup.dot --cron "0 3 * * *"

# List active schedules
reck schedule list

# Trigger a schedule manually (useful for testing)
reck schedule run <name>

# Remove a schedule
reck schedule remove <name>
```

**Note:** For project-level scheduling, `foundry.yaml` is the control layer. `reck schedule` manages factory-level recurring pipelines that operate across repos.

---

## Step 5: Foundry Post-Feature Hook

After every successful PR creation, Reckoner automatically calls:

```bash
foundry run post-feature
```

This is a **zero-config convention hook** — no wiring required. Opt in by defining a `post-feature` profile in the repo's `foundry.yaml`; if the profile doesn't exist, Reckoner silently continues.

```yaml
# foundry.yaml in the target repo
profiles:
  post-feature:
    gates:
      - id: security-scan
        run: rg -r "TODO|FIXME|HACK"
        allow_failure: true
      - id: test
        run: cargo test --workspace
        timeout: 5m
```

---

## Step 6: Checking Results

### Task status

```bash
reck status
```

Shows all tasks with their current state: pending, running, succeeded, failed.

### Logs

```bash
reck logs <task-id>
```

Reck preserves logs from completed tasks. Use the task ID from `reck status` output.

### Linting a repo

```bash
reck lint my-repo
```

Runs toolchain + architectural linters against the repo without provisioning a full task container. Useful for quick health checks.

---

## Step 7: Observability

```bash
# Start Loki + Grafana infra (run once per machine)
reck infra up

# Open dashboard in browser
reck observe
```

The observability stack aggregates logs from all tasks. Run `reck infra` once to provision it; `reck observe` opens the Grafana dashboard.

---

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Passing `--pipeline` without an intent source | Add exactly one of `--prompt`, `--spec`, or `--epic` |
| Forgetting `--no-pr` for exploratory tasks | Always use `--no-pr` when you want to review before committing to a PR |
| Not running `reck sync` before a task | Reck does not auto-sync; run `reck sync` manually or schedule it |
| Using crontab/launchd for scheduled pipelines | Use `reck schedule` for factory-level; `foundry.yaml` for project-level |
| Skipping `reck doctor` when something fails | Run `reck doctor` first to check container runtime, repo integrity, infra health |
| Not setting `working_dir` after `reck add` | Set it so PR branches can be checked out locally for review |

## Step 8: Diagnostics

```bash
reck doctor
```

Checks: container runtime availability, repo registration integrity, schedule daemon status, infra health. Run this first when anything behaves unexpectedly.

```bash
reck config
```

Shows current configuration (paths, defaults, active model). Useful for verifying what `reck task` will use before running a task.

## Limitations
- Use this skill only when the task clearly matches the scope described above.
- Requires `reck` CLI to be installed and a container runtime (Docker/Podman) to be available.
- Tasks execute inside containers — host filesystem access is limited to registered repo paths.
- Does not manage CI/CD pipelines; use foundry.yaml for local quality gates and schedules.
- Stop and ask for clarification if the repo registration, task scope, or execution environment is unclear.
