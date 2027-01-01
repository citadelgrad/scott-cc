# Method for the skill evals

Use this method each time, so that you can compare a new run with an old run. It
is for a person or an agent that did not see the earlier work.

## The question

Does a skill make the same model do better work on the same task? Each case runs
two times in the same conditions: with this plugin, and without it. The
difference between the two scores is the effect of the skill.

## What must stay the same

A comparison is fair only when one thing changes: the text of the skill. Each
saved run records all of these items, and the report compares them for you.

| Item | If it is different |
|---|---|
| Case files (prompt, graders, scaffold) | Do not compare. Make a bridge run. |
| Model and judge model | Do not compare. Make a bridge run. |
| Settings in `tools/run.py` | Do not compare. Make a bridge run. |
| Claude Code version | Compare with caution. Look at the control. |
| Number of runs, computer type | Compare with caution. |
| Skill files | This is the change that you measure. |

Each run has its own empty home folder and a sandbox. Your `CLAUDE.md`, settings,
other plugins and MCP servers do not have an effect. The "with" side loads the
full plugin, and this includes its hooks and its other skills.

**The control.** The score without the plugin cannot change because of a skill
edit. If it moves between two runs, the model service, the CLI or chance moved it.
Then do not say that the skill caused a change of the same size.

**Bridge run.** When you must change the model, the judge, the settings or a
case, run the old version and the new version on the same day with the same skill
files. Save both. The pair shows how much the change itself moves the scores. The
new version is then the baseline for later runs.

## Procedure

1. **Count the skill use.** Run `make skill-usage`. It counts calls by the model
   and typed slash commands, and it counts each log record once. Direct reads of
   `SKILL.md` are shown but are not calls. It saves a private snapshot in
   `~/.claude/skill-evals`, because Claude Code deletes old logs.
2. **Check the selection.** Test a skill if it is ours, if it is used often and
   recently, and if a case costs less than about $1 for each run. If a new skill
   agrees with these rules, add cases for it.
3. **Get a clean checkout.** The files in `skills/` must be committed.
4. **Run everything.** Run `make skill-evals`. This makes 3 runs for each case on
   each side, and saves one file in `evals/runs`. Do not change `tools/run.py`.
5. **Open the report.** Run `make skill-report`. Select the new run and the last
   full run. Read the fairness check before you read the scores.
6. **Read the answers** for each grader that failed. Decide if the skill, the
   grader or the judge was wrong. Do not change a skill because of a score only.
7. **Repeat each surprise** with `--runs 6` before you believe it.

## Test a change to a skill

1. Save the change as a patch, for example in `evals/patches`. Do not edit the
   skill yet.
2. Run the case that shows the problem, 6 runs, without and with the patch:

   ```sh
   evals/tools/run.py --case CASE --runs 6 --save --label current
   evals/tools/run.py --case CASE --runs 6 --save --label patched \
     --patch evals/patches/CHANGE.patch
   ```

3. Run all cases of that skill with the patch and the usual 3 runs. This finds
   damage in other cases.
4. Accept the change if the problem grader improves, the "chance" value in the
   report is less than 5%, and no other grader gets worse.
5. Apply the patch and delete the patch file. The saved runs contain its text.
   Some skills have packaged copies with checksums, and `make
   verify-distribution` fails if you do not update them.

The runs of 2026-12-31 are an example: they tested the change that stopped
`acceptance-criteria` from adding test stubs to ticket text.

## How sure a result is

The report shows a "chance" value for each grader (Fisher's exact test, two
sides). It is the probability of a gap of this size when nothing changed.

| Result | Chance |
|---|---|
| 0 of 3 against 3 of 3 | 10% |
| 0 of 6 against 6 of 6 | 0.2% |
| 1 of 6 against 6 of 6 | 1.5% |
| 2 of 6 against 6 of 6 | 6% |

Thus 3 runs are sufficient to find a possible problem, but not to prove one. The
report has many graders, so expect some low values by chance alone.

## How scores are made

- A grader gives pass or fail. A run score is the part of the grader weight that
  passed. A case score is the mean of its runs.
- `regex`, `file_exists` and `tool_used` graders are exact. An `llm` grader gives
  three votes by the judge model, and the majority decides.
- Two equal scores can hide different failures. Without the skill,
  `ac-bug-ticket` lost points for process items such as "tests pass". With the
  skill, it lost the same points for test stubs. Always read the checks.
- `skill-fired` shows if the skill loaded. It is part of the score only in the
  `*-trigger` cases.

## Rules for cases

- This repository is public. Use invented data, never text from a real session.
- Base a case on a real use that you see often in the logs.
- Prompts name the skill, so that the case tests the content of the skill. Only
  the `*-trigger` cases test if a natural request loads it.
- Prefer exact graders. Give each `llm` grader one question, and write what is
  acceptable. Read at least three answers before you trust a new grader.
- A case edit makes a new fingerprint. Old runs of that case are then not
  comparable, so make a bridge run.

## Known limits

- The `pas-*` prompts use a slash command that does not exist without the plugin.
  Their score without the skill is only a rough reference. They do not run PAS.
- The `ar-*` cases are too easy. Opus passes them without the skill, so they can
  show damage but not improvement.
- The judge and the tested model are the same model. Sonnet as the judge gave
  false failures in the first trials.
- The first baseline was recovered from an HTML report. It has no tool calls, and
  no answers for `ac-trigger`, `ar-trigger` and `pas-author-codex`.
- Usage counts are for Claude Code on one computer. For 2026, the main logs start
  in March. Use in Codex and other tools is not counted.

## Prompt for an agent

```text
Run the periodic skill evals in the scott-cc repository. Read
evals/METHODOLOGY.md first and obey it. Do not change cases, graders, models or
settings. Do steps 1 to 7. Then tell me: which comparisons are fair, which
scores changed, if the control also changed, and which answers you read. Propose
skill changes only as patches in evals/patches, and test each one as the method
says. Do not commit, and do not edit files in skills/.
```
