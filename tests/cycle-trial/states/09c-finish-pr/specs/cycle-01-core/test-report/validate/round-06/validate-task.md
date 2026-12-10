# Fix worklist — cycle-01-core, round 6

**Report:** `../validation-report.md` — round 6
**Fix attempt:** 1/3
**State:** 0 open · 1 done

_The failed items of the round that this fix corrects: every `Must fix`, and the `Suggested` / `Nice to have` chosen for fixing. The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this same folder. No fix goes into `tasks.md`. The list of a closed round is not rewritten._

- [x] **MF-01** · code review · Must fix · fixer: `as-review-fixer`
      **What is wrong:** `ServiceStartupTest.java:55` hard-codes `version=0.1.0` in the startup-line assertion; the PR round bumps `VERSION` and the pom before it re-runs the tests, so the assertion would fail. The complete description: `code-review.md`, under `MF-01`.
      **Where:** `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java:55`
      **Evidence:** `code-review.md`
      **Check:** `mvn -q verify -Dgroups=integration`
