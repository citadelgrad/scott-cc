# Choose proof from the failure

Inspect neighboring tests and CI first. For each criterion ask what specific incorrect implementation would still pass today's suite. Select all material risks below. Start with the cheapest check that distinguishes correct from incorrect behavior, then add another layer where a different failure can escape. Keep working existing tests and name them. Describe new ones by proposed name, setup, action and observable result. Include negative cases where a happy path would miss the risk.

| Risk tag | Default method | What makes it useful |
|---|---|---|
| rule | unit | Isolated decision or transformation. Exercise exact cutoffs, empty cases and near misses. |
| boundary | integration | Components can disagree. Cross the actual local router, database, queue or adapter. Assert persisted effects, access control and failure rollback. Stub paid or external effects at the edge. |
| invariant | property | Many inputs or sequences must obey a law. Specify generator domain, independent oracle or invariant, shrinking and replay of a counterexample. Include deterministic examples at extremes. |
| parser | fuzz | Irregular, malformed or truncated inputs enter a local parser. Use a bounded synthetic corpus, time or case limit, termination and valid-result/error oracle. Save minimal failing inputs. |
| critical-rule | unit + mutation | A subtle branch error could silently cause material harm. Target changed predicates with meaningful mutants such as flipping a cutoff. Require the relevant test to fail. Inspect survivors and document equivalents. Avoid a repo-wide score chase. |
| workflow | e2e | Correctness depends on the assembled user journey. Use a real local browser, device or CLI and synthetic fixtures. Assert the end state, including relevant responsive or accessibility behavior. |
| race | concurrency | Ordering affects correctness. Force competing operations with a barrier and independent connections. Assert final state, uniqueness and bounded completion. |
| compatibility | contract | Old clients or saved data must keep working. Check representative fixtures against both versions or a trusted reference. |
| performance | benchmark | Compare the same workload and environment against a baseline, specified metric and user or project threshold. Cap repetitions. |
| content | inspection | Docs or visual copy only. Name the source of truth and exact review or rendering steps. Run applicable link or build checks. |

The editable risk-to-method mapping lives in assets/defaults.json. A criterion's tests object uses **method names** as keys. Combine tags only where justified. Use multiple criterion IDs for different assertions. Include explicit user-required methods even if the defaults would skip them. A wording fix usually needs inspection. A CSV import may need parser, invariant and boundary checks on different criteria. Do not add frameworks by default.

If the default method is genuinely unsuitable, provide an exceptions entry keyed by omitted method with the reason, substitute and residual gap. Include the substitute in tests. For example, when a mutation runner is absent, use a targeted reversible fault in a disposable copy and prove the test goes red, or disclose reduced confidence if only boundary examples are feasible. Never waive a user-required gate or use an exception just to turn a failure green.

During execution compare baseline and final results. Confirm new checks fail for the intended defect where feasible. Distinguish existing failures, unavailable checks, untested risks and passes. A coverage percentage alone cannot prove behavior.
