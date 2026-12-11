# Code review — cycle-01-core, round 8

**Review state:** finished
**Round:** 8 — full round
**What it reviewed:** the complete diff (`review-input/review.diff`, 29 files in the diff; the framework's own files are not in it)

## Summary

The change builds the three order endpoints, the input rules, the duplicate rule and the error format as the spec describes, and the layers follow the prescribed architecture with no outgoing call. The round-6 fix holds: the startup-line assertion now reads the `VERSION` file, so the version bump of the PR round no longer breaks it, and every new test body asserts on the response or the state. No blocking problem was found; the items below are the non-blocking points of rounds 6 and 7 that are still true (with refreshed line numbers), plus one new test-typing refinement. All 29 files of the diff were read, including the tests, the Sonar plugin instance and the hook skeleton; nothing was left out.

## Items of the previous round

_(not applicable — full round)_

## Must fix

None.

## Suggested

- **SG-01** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:15` — The class comment says the handler "turns the domain exceptions into application/problem+json answers", but it now also answers the framework errors with their own status and the catch-all 500 with a fixed detail. The comment is incomplete, not wrong; extend it so the handler reads as the one place that shapes every error answer.
- **SG-02** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:46` — A 405 answer loses its `Allow` header: the `fallback` builds a new answer from the status and does not copy the headers of the Spring error, and RFC 9110 requires `Allow` in every 405. Copy the `Allow` header when the exception is a method-not-supported one, and assert it in the 405 case of `frameworkErrorsUseProblemFormat` (`OrderApiTest.java:174`). Non-blocking: status, code and body are right.
- **SG-03** — `README.md:36` — The list of result lines names six codes and says they are all at INFO. The handler also logs `NOT_FOUND` and `METHOD_NOT_ALLOWED` at INFO, and `INTERNAL_ERROR` at ERROR with the cause. Add the codes, and state the level of the 500 line.
- **SG-04** — `README.md:16` — The documented startup command (and the debug command at `README.md:26`) names the jar `target/order-service-0.1.0.jar`; after the version bump of the merge the file name changes, and the documented command points at a jar that is not built. Name the jar with a wildcard (`target/order-service-*.jar`), or make the version bump keep the README in step.
- **SG-05** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:26` — `String.format("ORD-%04d", counter)` yields a 5-digit id (`ORD-10000`) from the 10,000th order, while the spec's Order table defines a 4-digit counter. The Risks section accepts the limit, but the code neither enforces nor reports it. Unreachable in practice in this in-memory POC; the decision (a cap with a clear error, or a wider format written into the spec) belongs to the spec owner.
- **SG-06** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:88` — `peer.stop(0)` runs inside the test method, on a static listener shared by the class. A second test method added to this class would run against the stopped listener, and its zero-request guard would then pass without proving anything. Stop the listener only in `@AfterAll`, or give the outage step its own listener.
- **SG-07** — `src/main/java/org/example/tariffchange/order/api/OrderController.java:57` — The branch `body == null || body.isBlank()` is not covered: no test sends a POST without a body or with an empty or blank one. Add that case to the invalid-input test with its `400 VALIDATION_FAILED` answer; the spec row "the body is not a JSON object" covers it.
- **SG-08** — `pom.xml:73` — The Surefire `statelessTestsetReporter` block (phrased test-case names in the XML) is not in the plan's `[P-BUILD]` pom snippet, so the build differs from the plan's change details. The change itself is harmless and useful for the evidence; either add it to the plan's pom snippet or remove it from the pom.
- **SG-09** — `specs/cycle-01-core/plan.md:1211` — The TC-27 row still states the expected startup line with the literal `version=0.1.0` (the same literal stands in the verification step at `plan.md:1220`), while the test now compares with the content of the `VERSION` file. After the next bump the plan would describe a line the test no longer expects. Write the expected value as `version=<VERSION>` in the TC-27 row and in its verification step. Documentation only; the code is correct.

## Nice to have

- **NH-01** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:44` — `findByCustomerNewestFirst` inserts at index 0 of an `ArrayList` for every match, which is quadratic in the number of orders. Iterating the map in reverse, or using a `Deque`, gives the same result in linear time. Not blocking.
- **NH-02** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:61` — The `if (peer == null) { startPeer(); }` fallback in `peerUrls` is never reached, because JUnit runs `@BeforeAll` before the Spring context loads the dynamic properties. Its comment ("The listener must exist before the context starts, so it is created here when needed") describes a case that does not occur. Remove the fallback, or correct the comment.
- **NH-03** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:172` — The `frameworkErrorsUseProblemFormat` test has no row id in its `@DisplayName` (its TC-28 link is only in a code comment), so its test-case name in the XML carries no traceable id. Its `DELETE` 405 case is also asserted twice (lines 174–175 and 186–187); the second block adds only the `detail` check and can be merged into the first.
- **NH-04** — `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java:20` — `NOW` repeats the value of `FixedClockConfig.NOW`; referencing the shared constant keeps the two in step.
- **NH-05** — `src/main/java/org/example/tariffchange/order/StartupLogger.java:27` — The `"unknown"` fallback for a missing `BuildProperties` bean is not covered by any test. It is unreachable in the normal build (the `build-info` goal always writes the file); a short unit test with an empty `ObjectProvider` would prove it, or the branch can stay as it is.
- **NH-06** — `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java:43` — New in this round: the info call uses a raw `ResponseEntity<Map>` and the build object is taken through an unchecked `(Map<?, ?>)` cast at line 45. Read it with a typed `ParameterizedTypeReference<Map<String, Object>>` so that the compiler checks the body type. If the body were ever null, the test would fail with a `NullPointerException` instead of a clear assertion. Test-only type-safety refinement; not blocking.
