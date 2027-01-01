# Skill evals

These evals measure the most-used skills in this plugin. Run them every two or
three months, after a change to one of the skills, and when a new model comes
out. They use `claude plugin eval` and your signed-in Claude subscription.

To compare two runs, obey [METHODOLOGY.md](METHODOLOGY.md). It says what must
stay the same, how to test a change, and has a prompt for an agent.

```sh
make skill-usage                       # count the skill use, save a snapshot
make skill-evals                       # all cases, 3 runs, then the report
make skill-evals SKILL=pas-pipeline    # one skill
make skill-report                      # build the report again, no model calls
```

A full run takes about 8 minutes and costs about $15 to $20 at API prices.

## Saved data

| Data | Location |
|---|---|
| Runs: answers, votes, tool calls, fingerprints | `evals/runs/*.json` |
| Candidate changes to skills | `evals/patches/*.patch` |
| Usage snapshots (private) | `~/.claude/skill-evals/usage/` |
| Interactive report (private) | `~/.claude/skill-evals/report.html` |

Each run file also contains a copy of its case files. Never edit a saved run.

## Cases

| Cases | Skill | What they test |
|---|---|---|
| `ac-*` | `acceptance-criteria` | Ticket coverage, short checklists, vague tickets, real tests, trigger |
| `ar-*` | `adversarial-reviewer` | A planted bug, a clean diff, instructions hidden in code, trigger |
| `pas-*` | `pas-pipeline` | A Codex pipeline, a run after an edit, the cost of a launch dry run |

`pas-pipeline` cannot be called by the model, so its prompts use the slash
command. Without the plugin that command does not exist, so its `none` score is
only a rough reference. The cases do not run PAS.

## Add or change a case

Copy a case directory. `prompt.md` has the settings and the prompt, and each
file in `graders/` is one check. A case that needs files has a `scaffold.sh` and
a `case.yaml` that names it.

Obey the rules for cases in [METHODOLOGY.md](METHODOLOGY.md). Update the PAS
cases when `skills/pas-pipeline` moves to a new PAS version.
