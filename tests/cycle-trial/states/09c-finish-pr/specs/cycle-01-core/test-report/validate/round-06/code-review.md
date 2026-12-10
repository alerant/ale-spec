# Code review — cycle-01-core, round 6

**Review state:** finished
**Round:** 6 — full round
**What it reviewed:** the complete diff (`7c0d510a5c95...HEAD`, worktree included) — 29 code files of the cycle; 9 framework files and 194 design/generated/lock files left out

## Summary

The change builds the three order endpoints, the input rules, the duplicate rule and the error format as the cycle specifies, and the layers follow the prescribed architecture with no outgoing call. Every test method asserts on the response or the state, and every test row of the spec has a test. One blocking problem was found: a test hard-codes the product version, so the PR round after the version bump would fail; the other items are non-blocking maintenance points (the 405 `Allow` header, the README lists, and a few test-code traps). All 29 code files of the diff were read, including the tests and the Sonar plugin instance (disabled, and no secret in it); the unfilled trial hook skeleton is the installer's and inert while the trial deploy is `not-needed`, so it was not flagged. Nothing was left out of the review.

## Items of the previous round

_(not applicable — full round)_

## Must fix

- **MF-01** — `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java:55` — The startup-line assertion hard-codes `version=0.1.0`, while the spec defines the line as `version=<VERSION>`. The PR path bumps `VERSION` and the pom (`versions:set`) before the PR round runs the same tests on the cycle branch, so there the startup line reads `version=0.2.0` and `m1_1_01_jsonLogsWithoutBanner` fails: the merge gate cannot go green. Compare against the content of the `VERSION` file, as `m1_1_01_healthAndInfoOnPort8080` already does; the literal `0.1.0` of the plan's TC-27 has the same problem and should follow.

## Suggested

- **SG-01** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:15` — The class comment says the handler "turns the domain exceptions into application/problem+json answers", but it now also answers the framework errors with their own status and the catch-all 500 with a fixed detail. The comment is incomplete, not wrong; extend it so the handler reads as the one place that shapes every error answer.
- **SG-02** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:42` — A `405` answer loses its `Allow` header: the catch-all `fallback` builds a new answer from the status and does not copy the headers of the Spring error, and RFC 9110 requires `Allow` in every 405. Copy the `Allow` header when the exception is a method-not-supported one, and assert it in the 405 case of `frameworkErrorsUseProblemFormat`. Non-blocking: status, code and body are right. This is the round-03 item, still open.
- **SG-03** — `README.md:36` — The list of result lines names six codes and says they are all at INFO. The handler also logs `METHOD_NOT_ALLOWED` and `NOT_FOUND` at INFO, and `INTERNAL_ERROR` at ERROR with the cause. Add the codes, and state the level of the 500 line. This is the round-03 item, still open.
- **SG-04** — `README.md:16` — The documented commands (here and at `README.md:26`) name the jar `target/order-service-0.1.0.jar`; after the version bump of the merge the file name changes, and the documented command points at a jar that is not built. Name the jar with a wildcard (`target/order-service-*.jar`), or make the version bump keep the README in step.
- **SG-05** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:26` — `String.format("ORD-%04d", counter)` yields a 5-digit id (`ORD-10000`) from the 10,000th order, while the spec's Order table defines a 4-digit counter. The Risks section accepts the limit, but the code does not enforce or report it. Unreachable in practice in this in-memory POC; the decision (a cap with a clear error, or a wider format written into the spec) belongs to the spec owner. This is the round-05 item, still open.
- **SG-06** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:88` — `peer.stop(0)` runs inside the test method, on a static listener shared by the class. A second test method added to this class would run against the stopped listener, and its zero-request guard would then pass without proving anything. Stop the listener only in `@AfterAll`, or give the outage step its own listener. This is the round-05 item, still open.
- **SG-07** — `src/main/java/org/example/tariffchange/order/api/OrderController.java:57` — The branch `body == null || body.isBlank()` is not covered: no test sends a POST without a body or with an empty one. Add that case to the invalid-input test with its `400 VALIDATION_FAILED` answer; the spec row "the body is not a JSON object" covers it. This is the round-05 item, still open.
- **SG-08** — `pom.xml:73` — The Surefire `statelessTestsetReporter` block (phrased test-case names in the XML) is not in the plan's `[P-BUILD]` pom snippet, so the build differs from the plan's change details. The change itself is harmless and useful for the evidence, but either add it to the plan's pom snippet or remove it from the pom.

## Nice to have

- **NH-01** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:44` — `findByCustomerNewestFirst` inserts at index 0 of an `ArrayList` for every match, which is quadratic in the number of orders. Iterating the map in reverse, or using a `Deque`, gives the same result in linear time. This is the round-01 item, still open; not blocking.
- **NH-02** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:61` — The `if (peer == null) { startPeer(); }` fallback in `peerUrls` is never reached, because JUnit runs `@BeforeAll` before the Spring context loads. Its comment ("The listener must exist before the context starts, so it is created here when needed") describes a case that does not occur. Remove the fallback, or correct the comment.
- **NH-03** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:172` — The `frameworkErrorsUseProblemFormat` test has no row id in its `@DisplayName` (its TC-28 link is only in a code comment), so its test-case name in the XML carries no traceable id. Its `DELETE` 405 case is also asserted twice (lines 174–175 and 186–187); the second block adds only the `detail` check and can be merged into the first.
- **NH-04** — `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java:20` — `NOW` repeats the value of `FixedClockConfig.NOW`; referencing the shared constant keeps the two in step.
- **NH-05** — `src/main/java/org/example/tariffchange/order/StartupLogger.java:27` — The `"unknown"` fallback for a missing `BuildProperties` bean is not covered by any test. It is unreachable in the normal build (the `build-info` goal always writes the file); a short unit test with an empty `ObjectProvider` would prove it, or the branch can stay as it is.

