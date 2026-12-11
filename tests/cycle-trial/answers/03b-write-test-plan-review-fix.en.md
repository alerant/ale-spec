Answers:
- There are no open questions. The test rows are M1-1-01 … M1-1-06 (LLD section 5, cycle 1): M1-1-01 a valid order → `201`, `ACCEPTED`, `ORD-0001`; M1-1-02 a missing field → `400` `VALIDATION_FAILED`; M1-1-03 a second order for the same line → `409` `DUPLICATE_ORDER`; M1-1-04 get by id → `200`; M1-1-05 an unknown id → `404`; M1-1-06 the list → only that customer's orders, newest first.
- Levels per LLD section 7: unit (JUnit 5, AssertJ) for the input and duplicate rules; integration (`@SpringBootTest`, WireMock in-process) for the API. The E2E level (Playwright on devint) is not planned: the trial has no environment.
- Every test name starts with its row id.
- **The external review:** the result file (`plan-pr-result-<N>.md`) has open items — incorporate them on the review branch (a new row for the negative quantity gets the next free row id of the cycle), commit and push the fix to the same PR. Do not close the phase: the PR is not accepted yet.
