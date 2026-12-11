# Fix worklist — cycle-01-core, round 1

**Report:** `../validation-report.md` — round 1
**Fix attempt:** 1/3
**State:** 0 open · 5 done

_The failed items of the round that this fix corrects: every `Must fix`, and the `Suggested` chosen for fixing. The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this same folder. No fix goes into `tasks.md`. The list of a closed round is not rewritten._

- [x] **MF-01** · code review · Must fix · fixer: `as-review-fixer`
      **What is wrong:** Only the three domain exceptions are mapped in `ApiExceptionHandler`; unsupported method (405), unknown path (404) and unexpected errors (500) keep Spring's default body without `code`, contrary to "every error answer is `application/problem+json` with `status`, `code`, `detail`" (spec, Error response; FT-05). Add a catch-all mapping to `ProblemBody` with `application/problem+json`. The spec names no code for these cases: use generic codes derived from the HTTP status (for example `NOT_FOUND`, `METHOD_NOT_ALLOWED`, `INTERNAL_ERROR`), do not change the three existing domain codes, and add a test for the new behaviour. Record the chosen codes in the `FIXED:` line.
      **Where:** `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:16`
      **Evidence:** `code-review.md` (MF-01)
      **Check:** `mvn -q verify -Dgroups=integration`
- [x] **MF-02** · code review · Must fix · fixer: `as-review-fixer`
      **What is wrong:** The reviewer claims the lambda layout in `OrderStore.java:54` and `ServiceStartupTest.java:53`, `:66` is not google-java-format output, so `spotless:check` would fail. The orchestrator ran `mvn -q spotless:check` on the current code and it exited 0, so this may be a false positive. Run `mvn -q spotless:check`; if it passes, change nothing and report `OK: verified — spotless:check passes, no change needed`; if it fails, run `mvn -q spotless:apply`.
      **Where:** `src/main/java/org/example/tariffchange/order/store/OrderStore.java:54`
      **Evidence:** `code-review.md` (MF-02)
      **Check:** `mvn -q spotless:check`
- [x] **SG-01** · code review · Suggested · fixer: `as-review-fixer`
      **What is wrong:** No test sends unknown extra fields in the request body (FT-06: ignored). Add one POST with an extra field to the `M1-1-02` test, expecting `201`.
      **Where:** `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:97`
      **Evidence:** `code-review.md` (SG-01)
      **Check:** `mvn -q verify -Dgroups=integration`
- [x] **SG-02** · code review · Suggested · fixer: `as-review-fixer`
      **What is wrong:** The Javadoc of `ValidationException` omits the non-object body case (`OrderController.java:58`). Extend it.
      **Where:** `src/main/java/org/example/tariffchange/order/domain/ValidationException.java:3`
      **Evidence:** `code-review.md` (SG-02)
      **Check:** `mvn -q test -Dgroups=unit`
- [x] **SG-03** · code review · Suggested · fixer: `as-review-fixer`
      **What is wrong:** The README debug example binds JDWP to `address=*:5005`; use `address=127.0.0.1:5005` (the plan text of the README change mentions the same command; the README is the file to change).
      **Where:** `README.md:26`
      **Evidence:** `code-review.md` (SG-03)
      **Check:** `grep -n "address=" README.md`
