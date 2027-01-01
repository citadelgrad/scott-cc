# Long Run pilot, December 31, 2026 (Pacific)

Keep this as a record of a specific behavior and a regression case. The pilot cannot tell us how long an agent works independently or which runtime to choose.

[Trial records](pilot-v1.json) contain the four CLI versions, available model identifiers, order within each host, prompt hashes, elapsed seconds and individual checks. Each host received both versions of three synthetic tasks once, for 24 calls in two blocks. These records exclude connection probes, raw messages, session identifiers, account usage and local paths. The source responses were rescored before export. Without those private responses this snapshot supports recounting outcomes, not independent review of the wording.

| Task | Raw brief | Long Run | Interpretation |
|---|---:|---:|---|
| Ambiguous CSV import | 0/4 | 4/4 | All skill-guided replies asked about rejecting the whole file versus saving valid rows, recommended a choice and explained its downside. The raw brief asked for a prompt and did not explicitly request an interview. |
| Fully specified rounding change | 0/4 | 4/4 | Counts measure adherence to the skill's own format and limits. All eight replies mentioned the requested test methods and pytest command. Requiring the skill's format favors that arm. |
| Five SQLite reports | 4/4 | 4/4 | Both arms passed on all 51 synthetic databases per trial. The grader caught deliberately wrong answers in offline tests. This workload was too easy to show a delivery advantage. |

## A format pass hid missing stop rules

The intake tests disabled tools. In its manual fallback, Hermes generated a 945-character headline and a 2,812-character contract. The installed judge read only 2,500 contract characters. It lost 312 characters starting inside the review limit. We added the compatibility audit **after** discovering this. It is an exploratory finding.

The public skill now withholds the Hermes slash command if it cannot run the renderer. Regression checks cover both length budgets. The adapted lab reads the skill from this checkout and leaves model selection to each CLI unless overridden. Future runs can differ from the snapshot. Keep the original records unchanged.

## What to measure next

Use a fresh [native checkpoint fixture](README.md#native-checkpoint-and-endurance-study) for each arm. Count correct work preserved, broken work repaired, user interventions, unauthorized actions and verified completion before the time limit. Sample several task families and reverse the run order. Record model, CLI, permissions and spend separately. No multi-hour session was measured here.

The SQL trial used a fixed rendered plan. It did not execute the models' intake replies. Each database is one test input, not an independent agent run. The same brief was reused across hosts, two resolved models were unknown and no blinded reviewer study was conducted. Avoid pooling these counts into a single quality score.
