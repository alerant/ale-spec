# The test review — cycle-01-core, round 8

**Review state:** finished
**Round:** 8 — full round
**What it reviewed:** the tests of the cycle (`<target>...HEAD`, the test files) — according to `test-conventions.md`, `spec.md` and `plan.md`

## Summary

The tests check what the spec and the plan expect: every DoD item and every planned scenario has a test with real assertions on status, body, error code and order state, and the 32 unit and 12 integration tests of the round match the plan's test cases. The round-6 change in `ServiceStartupTest` reads the version from the `VERSION` file and compares it with the version the running service reports, which is as strict as the former hard-coded value. The only gap is the missing 415 case of the framework-error test, which is not blocking; the comparison with `test-conventions.md` was left out, because that file exists but holds no register yet (its status says it is not provided).

## Coverage

| Against | Test | Verdict |
|---|---|---|
| DoD-01 | `OrderApiTest > m1_1_01_createReturns201`; `OrderServiceTest > m1_1_01_validOrderSaved` | ✓ it checks the behaviour |
| DoD-02 | `OrderWithoutPeersTest > m1_1_01_noOutgoingCall` | ✓ it checks the behaviour (no outgoing call, counted by the listener) |
| DoD-03 | `OrderApiTest > m1_1_01b_idsConsecutive`; `OrderServiceTest > m1_1_01b_idsConsecutive` | ✓ it checks the behaviour |
| DoD-04 | `OrderApiTest > m1_1_02_invalidInputsRefused`; `OrderRulesTest > m1_1_02_*Refused` | ✓ it checks the behaviour |
| DoD-05 | `OrderApiTest > m1_1_03_duplicateIs409`; `OrderServiceTest > m1_1_03_duplicateRefused` | ✓ it checks the behaviour |
| DoD-06 | `OrderApiTest > m1_1_04_getById` | ✓ it checks the behaviour |
| DoD-07 | `OrderApiTest > m1_1_05_unknownIdIs404` | ✓ it checks the behaviour |
| DoD-08 | `OrderApiTest > m1_1_06_listNewestFirst`; `OrderServiceTest > m1_1_06_listNewestFirst` | ✓ it checks the behaviour |
| DoD-09 | `OrderApiTest > m1_1_06_listEmptyAndInvalid`; `OrderServiceTest > m1_1_06_listEmptyAndInvalid` | ✓ it checks the behaviour |
| DoD-10 | — | — outside the cycle (the post-merge pipeline); no test expected here |
| TS-01 | `OrderApiTest > m1_1_01_createReturns201`; `OrderWithoutPeersTest > m1_1_01_noOutgoingCall` | ✓ it checks the behaviour (the manual steps are not part of this review) |
| TS-02 | `OrderApiTest > m1_1_01b_idsConsecutive` | ✓ it checks the behaviour |
| TS-03 | `OrderApiTest > m1_1_02_invalidInputsRefused` | ✓ it checks the behaviour |
| TS-04 | `OrderApiTest > m1_1_03_duplicateIs409` | ✓ it checks the behaviour |
| TS-05 | `OrderApiTest > m1_1_04_getById` | ✓ it checks the behaviour |
| TS-06 | `OrderApiTest > m1_1_05_unknownIdIs404` | ✓ it checks the behaviour |
| TS-07 | `OrderApiTest > m1_1_06_listNewestFirst`; `OrderApiTest > m1_1_06_listEmptyAndInvalid` | ✓ it checks the behaviour |
| FT-10 | `OrderApiTest > frameworkErrorsUseProblemFormat` | ✗ partly: the 415 case is missing — see TSG-01 |
| Round-6 change: version read from `VERSION` | `ServiceStartupTest > m1_1_01_healthAndInfoOnPort8080`; `ServiceStartupTest > m1_1_01_jsonLogsWithoutBanner` | ✓ it checks the behaviour; the version is compared with the file and no longer hard-coded |
| Configuration keys (plan row) | `ServiceStartupTest > m1_1_01_healthAndInfoOnPort8080`; `ServiceStartupTest > m1_1_01_jsonLogsWithoutBanner` | ✓ it checks the behaviour |

## Must fix

None.

## Suggested

- **TSG-01** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:173` — The framework-error test covers the 405 and 404 answers and the 500 catch-all, but not the 415 answer for an unsupported media type. The spec names that code among the framework errors, and the plan's error-handler design names it too. A POST with a non-JSON content type (for example `text/plain`) would cover it cheaply: expected `415`, code `UNSUPPORTED_MEDIA_TYPE`, problem format. — measure: FT-10 (the framework-error codes of the spec) and the `[P-API]` error-handler design of the plan.

## Nice to have

- **TNH-01** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:154` — The twenty invalid inputs are checked in a plain loop, so the first mismatch stops the check and hides the rest. The plan asks for one method with an `assertAll` over the table, which would report every failing input at once. — measure: the expectation of TS-03 / TC-19 in the plan (`assertAll`).
- **TNH-02** — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java:62` — The `if (peer == null)` branch in the dynamic-property method cannot run, because the listener is already started in `@BeforeAll`. The static request counter is also shared by all methods of the class. This is harmless with the one method here, but a second method would inherit the count and the dead branch misleads a reader. — measure: the test data sheet of `OrderWithoutPeersTest` in the plan (listener started in `@BeforeAll`).
