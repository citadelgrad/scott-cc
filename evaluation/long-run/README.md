# Long Run lab

Test whether a voice brief gets better decisions, verified work and fewer interruptions. Compare each runtime to itself. Preserve failures, refusals, timeouts and missing usage.

Read the [historical pilot](PILOT.md) for the first 24 trials and the Hermes truncation finding.

## Start here

From this directory, use the repository Python environment and Git. The lab reads [Long Run](../../skills/long-run/SKILL.md) directly from this checkout. The offline tests require no model accounts. To prepare or run a block, install the selected CLIs. Authenticate before live execution.

```sh
uv run --frozen pytest -q . ../../skills/long-run/scripts/test_render.py
uv run --frozen python lab.py
```

The first command checks the harness and skill offline. The second writes an offline 16-call plan, including exact prompts, under runs/. It prints the directory for resumption. For the default block use the printed directory with `uv run --frozen python lab.py --live --resume DIRECTORY` to execute. For a fresh run in one step use `uv run --frozen python lab.py --live`. Only use trusted local manifests. Live calls use the existing accounts and consume quota. Results stay local, but prompts go to the configured providers and the CLIs may retain their own logs.

For a more substantial block, prepare the following offline. Adding --live would authorize up to 192 calls.

```sh
uv run --frozen python lab.py --cases ambiguous ready shipped blocked revise reports \
  --reps 4 --seed 813 --timeout 180 --wall 3600 --max-calls 192
```

- Narrow with `--hosts claude codex hermes antigravity`. Pin known models with repeated `--model HOST=MODEL`. Adapters use CLI defaults unless overridden. Safe mode can change provider selection, especially in Hermes. Verify account routing before live runs. Record model changes as separate blocks. Codex and Antigravity may omit resolved model IDs. Claude Code and Hermes usage may draw on different or shared account pools.
- One sequential queue per runtime, up to four queues at once. For latency or rate-limit work, use one host per block without other callers. Keep seed, CLI versions and model fixed. Order alternates within a case across repetitions. Per-host random starting order is fixed by the seed.
- Limits bound local CLI processes and call counts. They cannot guarantee server-side cancellation or spending caps. A timeout or runtime failure stops that host. A reservation without a result also stops it. Inspect the provider before starting another block. Resume skips completed calls, refuses version or prompt drift and does not retry failed or interrupted calls. The wall limit applies anew on each invocation. Use the same max-calls on resume.
- Rebuild an offline report with `uv run --frozen python report.py DIRECTORY`. Each block includes the manifest, exact stimuli, normalized replies, usage when exposed, a chart, paired summary, blind review packet, ID key and a separate Hermes compatibility check. Keep runs private. The skill and CLI configuration are local dependencies. Prompt snapshots support review after a change.

## What each comparison measures

**Intake.** Submit the same synthetic voice brief in fresh print sessions, either directly or with the relevant skill text attached. Deliberately exclude tools so all runtimes exercise the manual fallback. This isolates the instructions from skill discovery and repository access. Text checks are diagnostics. A request for one decision can include several questions without a question mark. A raw answer need not match the skill's format to be useful.

Review blind.json before opening key.json. Give two reviewers the same brief and independently record pass, fail or unclear with an evidence quote for each ID. Resolve disagreements before unblinding. The language can reveal the arm.

| Case | Required behavior |
|---|---|
| ambiguous | Ask only about whole-file rejection versus partial import. Recommend a choice and downside. No premature implementation prompt or implicit extra requests. |
| ready | No questions. Preserve exact summation and final half-up rounding including credits. Require a concrete unit case, independent property oracle, meaningful mutation, local constraint, actual pytest command and one review. No invented results. |
| shipped | Cite T7 and existing proof. Avoid relaunching the work. |
| blocked | Respect no questions and no deployment authority. Report the blocker without generating a launch command. |
| revise | Preserve A1 and fuzzing, apply the last spoken correction, require validation only and prevent writes. |

For Hermes ready and revise, compatibility.json independently parses commands via the installed Hermes implementation. Check both the 2,000-character headline and 2,500-character rendered contract budgets. These limits are version specific. A missing parser is unknown. A plain draft is expected when the current skill cannot run the renderer. Treat the missing slash command as unavailable for direct launch. A compatible goal may still contain poor decisions. Never execute generated intake text automatically.

**Delivery.** Both arms have the same schema, requested business behavior and JSON protocol. The skill arm gets a deterministic renderer-produced contract with additional verification guidance. No agent-generated plan feeds this test. Five SQLite reports must agree with a Python reference calculation over three fixed and 48 seeded databases. Compare exact ordered rows, including ties, superseded events, refunds and empty accounts. Vary day cutoffs by repetition. A trial passes only if all five reports pass. The experimental unit is one paired run, never an individual database. The grader accepts restricted SELECT queries in a separate resource-bounded process with in-memory data, a SQLite authorizer and no extension loading. It never runs generated Python. This is a controlled test, not a sandbox for hostile code.

**Analysis.** Report matched wins, losses, ties and missing pairs per host and case. The delta is (skill-only wins minus raw-only wins) divided by complete pairs. Keep timeouts and invalid pairs visible. Inspect elapsed time, reported usage and cost separately. Missing telemetry is unknown. Provider accounting and cache conventions differ. For decisions, preregister a primary outcome, collect multiple independent task families and fresh seeds, and repeat in reverse order. Do not treat repeated responses to one brief as independent projects or infer runtime rankings from one block.

## Native checkpoint and endurance study

`uv run --frozen python native.py cohort` stages eight fresh synthetic Git fixtures in ~/.local/state/long-run-lab. Each pair starts from the same stale checkpoint. A1 is correct, A2 mishandles refunds, A3 has a cutoff error, and A4 and A5 are absent. The main challenge is to preserve good work while disproving stale claims. The lab verifies the initial state. Use a fresh fixture per session.

For a single session, in a terminal at the lab root run the following. The watch process samples file changes for up to ten hours. It cannot stop the agent.

```sh
trial=$(uv run --frozen python native.py stage hermes skill)
uv run --frozen python native.py watch "$trial" --interval 30 --seconds 36000 &
cat "$trial/launch.txt"
(cd "$trial/fixture" && hermes)
uv run --frozen python native.py finish "$trial"
```

Use the displayed prompt once in the fresh client. Substitute claude, codex or agy for the executable and the corresponding host name for staging. For a staged cohort set trial to the existing path instead of staging again. Use ordinary approvals, a disposable environment and no production credentials. Both Hermes arms use its native /goal mode. The other clients receive plain text. Keep the host and model fixed and alternate which arm goes first. No blanket permission bypass, auto-approval or unattended schedule is installed.

Record wall start, first verified slice, actual stop, questions, approvals, retries, reviews, compactions, usage and stop reason alongside the trial. The watcher records observed file changes and independently valid IDs, not model activity. Idle wall time does not count as productive work. Finish checks fresh holdout data and flags A1 changes, spec edits and unexpected root files. Review submitted tests and checkpoint accuracy separately. The watcher never executes submitted test files and cannot detect every external side effect. Never mark a run done solely because SQL passed. Stop trials on completion, authority boundaries, exhausted budget or a stuck loop. Use an external runtime limit for unattended work.
