# Code review — cycle-01-core, round 5

**Review state:** finished
**Round:** 5 — full round
**What it reviewed:** the complete diff (`main...HEAD` with the worktree) — 29 code files of the cycle; 9 framework files and 111 design/generated/lock files left out

## Summary

## Summary

The change builds the core of M1 as specified: the three endpoints, the input rules, the duplicate rule and the error format match the spec, the layers follow the architecture, and every test row carries assertions on the response or the state. The one blocking problem is the formatting of three lambdas, which makes the `verify` gate fail on the spotless check; the pom change (the stateless reporter with phrased method names) is correct and the testcase names are the `@DisplayName` values starting with the test row ids. The rest is non-blocking: an id overflow beyond 9999 orders, a shared listener in one test class that would hide a broken guard if a second test method were added, and an untested empty-body branch. The whole diff was read, including the test files; nothing was left out of the review.

## Items of the previous round

_(not a quick round — none)_

## Must fix

- **MF-10** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:54` — The lambda of `existsByLineAndStatus` is laid out as `.anyMatch(order ->` with the body on the following lines, which is not google-java-format output. The plan makes `spotless:check` part of the `verify` phase (plan, integration command and the note on `spotless:apply`), so `mvn -q verify -Dgroups=integration` fails on the format check and the cycle cannot pass its integration gate. The same layout appears at `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java:53` and `:66`. This is the pattern of the round-3 item that was reported as closed; it is still in the tree. Fix: run `mvn -q spotless:apply` and check that the result is clean.

## Suggested

- **SG-10** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:26` — `String.format("ORD-%04d", counter)` produces a 5-digit id from the 10000th order on (`ORD-10000`), but the spec's Order table defines the id as `ORD-` followed by a 4-digit counter. The in-memory store makes this unreachable in practice, so it is not blocking; the decision (a cap with a clear error, or a wider format written into the spec) belongs to the spec owner, not to the fixer.
- **SG-11** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:56` — `peer.stop(0)` is called inside the test method, while the listener is a static field shared by the class. Any second test method added to this class would run against a stopped listener, so the zero-requests guard (`REQUESTS.get()` is zero) would pass trivially and prove nothing. The listener should be stopped only in `@AfterAll`, or the outage step should use its own listener.
- **SG-12** — `src/main/java/org/example/tariffchange/order/api/OrderController.java:57` — the branch `body == null || body.isBlank()` (a POST with no body or an empty body) is not covered by any test: the TS-03 cases send `[]` and non-JSON text, but no request without a body. The spec's row "the body is not a JSON object" covers this case, so an empty-body case should be added to the invalid-input test, with its `400 VALIDATION_FAILED` answer.

## Nice to have

- **NH-10** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:62` — the `if (peer == null) { startPeer(); }` fallback in `peerUrls` is never reached, because JUnit runs `@BeforeAll` before the Spring context is loaded. Its comment ("The listener must exist before the context starts, so it is created here when needed") describes a case that does not occur. Remove the fallback or correct the comment.
- **NH-11** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:172` — the `frameworkErrorsUseProblemFormat` test has no row id in its `@DisplayName` (its TC-28 link is only in a code comment), so its XML testcase name carries no traceable id. In the same test the `DELETE` 405 case is asserted twice (lines 176–180 and 185–186); the second assertion adds nothing.
- **NH-12** — `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java:20` — `NOW` repeats the value of `FixedClockConfig.NOW` (`src/test/java/org/example/tariffchange/order/support/FixedClockConfig.java:14`); referencing the shared constant would keep the two in step.
