# Fix worklist — cycle-01-core, round 2

**Report:** `../validation-report.md` — round 2
**Fix attempt:** drift-01 incorporation (the counter restarted by the drift)
**State:** 0 open · 4 done

_The open items of round 2 that are fixed through the `## drift-01` section of `tasks.md` (T084–T086). `MF-03` is closed by the spec drift (`FT-10`, already incorporated in spec, plan and tasks). The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this folder._

- [x] **SG-04** · code review · Suggested · fixer: `as-implement-fixer` · task T084
      **What is wrong:** no test covers the 500 `INTERNAL_ERROR` branch of the catch-all handler.
      **Where:** `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java`
      **Evidence:** `code-review.md`
      **Check:** `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#frameworkErrorsUseProblemFormat -Dsurefire.failIfNoSpecifiedTests=false`
- [x] **SG-05** · code review · Suggested · fixer: `as-implement-fixer` · task T085
      **What is wrong:** for a framework error `detail` is the raw exception message, which may expose parser text; use the standard reason phrase of the status (plan `[P-API]`, `FT-10`).
      **Where:** `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:42`
      **Evidence:** `code-review.md`
      **Check:** `mvn -q verify -Dgroups=integration`
- [x] **NH-01** · code review · Nice to have · fixer: `as-implement-fixer` · task T085
      **What is wrong:** `HttpStatus.resolve` is called twice; keep it in one local variable.
      **Where:** `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:43`
      **Evidence:** `code-review.md`
      **Check:** `mvn -q verify -Dgroups=integration`
- [x] **SG-06** · code review · Suggested · fixer: none — closed by the plan drift (`plan.md` `[P-README]` now shows `127.0.0.1:5005`)
      **What is wrong:** `plan.md:392` showed `address=*:5005`.
      **Where:** `plan.md`
      **Evidence:** `plan-drift-01.md`, item 2
      **Check:** `grep -n "address=127.0.0.1:5005" specs/cycle-01-core/plan.md`
