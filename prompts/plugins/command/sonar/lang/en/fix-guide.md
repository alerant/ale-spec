# The fix guide of the Sonar plugin

_The fixer agent (`as-implement-fixer`) gets this from the caller when an item of the Sonar plugin is on its worklist. The items come from the round's `plugins/sonar/result.json`; the evidence is the `plugins/sonar/sonar-report.md` in the round folder (the Quality Gate status, the failed conditions, the open findings by severity)._

## The items

- **A finding item** — `Sonar: <rule> <file>:<line> (<SEVERITY>)`: an open finding of `BLOCKER`, `CRITICAL` or `MAJOR` severity. The filtering has already happened: a `MINOR` or `INFO` finding is not an item, it stands in the report only — you write no fix for it. The fix happens in the code, according to the rule; switching the rule off, silencing the line with `NOSONAR` or rewriting the Sonar configuration is a weakening of the contract — the contract integrity gate restores it, and the loop stops.
- **A threshold item** — `Sonar QG: <condition>`, `threshold: true`: a condition of the Quality Gate failed (for example `new_coverage` below the threshold), without a blocking finding. It is not a code finding, so the way to fix it is a separate decision (below).

## The way of a threshold item

- **Fixable on the code side** (typically: missing test coverage on the new code, a duplication in the cycle's own code) → the worklist carries a concrete item (for example *"Cover the new branches of `<file>` with tests — the coverage condition is below the threshold"*); you fix this, without weakening the existing tests.
- **Outside the scope of the cycle** (inherited duplication, a project-level threshold, the coverage of code older than the cycle) → not a code bug: you do not fix it, you signal it to the caller (an escalation); the loop stops (VD5, the 7th non-fixable case), and the failure description gives the failed condition and the two suggestions (reviewing the threshold in the Sonar section, or a separate cycle).
- **No fixer starts with an empty worklist** — if the item does not tell which way is its own, ask the caller back, do not guess.
