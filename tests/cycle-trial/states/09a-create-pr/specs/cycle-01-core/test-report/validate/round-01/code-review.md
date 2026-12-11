# Code review — cycle-01-core, round 1

**Review state:** finished
**Round:** 1 — full round
**What it reviewed:** the complete diff (`7c0d510a5c95...HEAD`) — 29 files of the code of the cycle; 9 framework files and 111 design, generated or lock files left out

## Summary

The change builds the M1 order-service from an empty repository: create, get and list of orders, the input rules, the duplicate rule and the id counter are implemented as the spec describes, the layer rules of `conventions.md` hold, and the unit and integration tests assert on responses and state (none is an empty body). Two problems block the round: the error answers other than the three domain errors are not `application/problem+json`, and the code is not formatted for the `spotless:check` that the `verify` phase runs. The whole code diff was read; the 9 framework files and the 111 design, generated or lock files were left out, as the summary line states, and nothing was left unreviewed.

## Items of the previous round

_(not applicable — full round)_

## Must fix

- **MF-01** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:16` — The spec says every error answer is `application/problem+json` with `status`, `code` and `detail`, but only the three domain exceptions are mapped. Any other error answer keeps Spring Boot's default body, which has no `code` and is served as `application/json`. Examples: an unsupported method such as `DELETE /api/v1/orders/ORD-0001` (405), an unknown path (404), and an unexpected exception (500). The fix is a catch-all mapping to `ProblemBody` for the framework's own exceptions and for unexpected errors. If HLD section 4 names no code for these cases, the spec must be extended first (a drift), not invented in the code.
- **MF-02** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:54` — The lambda layout of `existsByLineAndStatus` is not google-java-format output, and the same applies to `ServiceStartupTest.java:53` and `:66`. The `spotless-maven-plugin` `check` goal is bound to the `verify` phase, so `mvn -q verify -Dgroups=integration` fails at `spotless:check` on this code. The plan's step 6 requires `mvn -q spotless:apply` before the build, and it was not run. The fix is to run `mvn -q spotless:apply` and check the result again.

## Suggested

- **SG-01** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:97` — FT-06 of the spec says unknown extra fields in the request body are ignored, but no test sends an extra field. The code ignores them (the body is read into a map and only the three fields are read), so the rule is currently unproven. Add one `POST` with an extra field to the `M1-1-02` test, expecting `201`.
- **SG-02** — `src/main/java/org/example/tariffchange/order/domain/ValidationException.java:3` — The Javadoc says the exception is for a missing field or a wrong format, but the controller also throws it for a body that is not a JSON object (`OrderController.java:58`). The description is incomplete rather than wrong: extend it to name the non-object body.
- **SG-03** — `README.md:26` — The debug example binds JDWP to `address=*:5005`, which exposes an unauthenticated debugger on every network interface of the host. Recommend `address=127.0.0.1:5005` in the example, so that the debug port is reachable from the local machine only.

## Nice to have

- **NH-01** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:44` — `findByCustomerNewestFirst` inserts at index 0 of an `ArrayList` for every match, which is quadratic in the number of orders. Iterating the map in reverse, or using a `Deque`, gives the same result in linear time.
- **NH-02** — `src/main/java/org/example/tariffchange/order/domain/OrderService.java:19` — The string constant `ACCEPTED` repeats the value of `OrderStatus.ACCEPTED`. Passing the enum name from the enum keeps one source of truth for the status text.
- **NH-03** — `src/main/java/org/example/tariffchange/order/domain/OrderService.java:36` — The duplicate check and the save are two separate synchronized store calls, so two identical requests at the same moment can both be saved. The spec leaves simultaneous requests out of scope, so this is a refinement only: one synchronized store method that checks and saves would close the window at no cost.
- **NH-04** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:148` — The loop over the 20 invalid inputs stops at the first failing row. The plan's TC-19 describes an `assertAll` over the table, which would report every failing row in one run.
- **NH-05** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:76` — The literal `2026-12-08T13:00:00Z` is repeated at lines 76 and 232, although `FixedClockConfig.NOW` already holds the same instant. Use the constant so that a change of the fixed clock cannot leave the tests inconsistent.
- **NH-06** — `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java:43` — `ResponseEntity<Map>` and `Map.class` are raw types, which produce unchecked warnings. A typed `Map<String, Object>` reference removes them.
- **NH-07** — `src/test/java/org/example/tariffchange/order/domain/OrderRulesTest.java:60` — The `@ValueSource` with a single value (also at lines 78 and 96 for the accepted cases) wraps one case in a parameterized test. A plain `@Test` states the same thing more directly.
