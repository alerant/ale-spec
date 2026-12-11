# drift-01 — Framework errors use the problem format with generic codes (plan)

**State:** applied
**Document:** plan
**Created by:** 07-validate · 2026-12-10
**Reason category:** missed
**DoD weakening:** none
**Approved by:** non-interactive validation run, all steps approved in advance · 2026-12-10

## Justification

The plan has to carry the rule of `spec-drift-01.md` (`FT-10`): the handler description of `[P-API]` names only the three domain exceptions, the test case that proves the framework errors does not exist (it was added by the fix of round 1 without a `TC-NN`), and the README debug command of `[P-README]` binds the debug port to every interface (`SG-03`, `SG-06`).

## Items

| # | place | what changes | old | new | affected identifiers |
|---|---|---|---|---|---|
| 1 | `[P-API]` change details, point 4 (`ApiExceptionHandler`) | the handler also covers the framework errors and unexpected failures | three domain handlers only | plus a catch-all: a framework `ErrorResponse` keeps its status and gets the status name as `code`; any other exception is `500` `INTERNAL_ERROR` with the fixed `detail` `Unexpected error`; the cause is logged | FT-10 |
| 2 | `[P-README]` change details | the debug start binds to the local machine only | `address=*:5005` | `address=127.0.0.1:5005` | P-README |
| 3 | `[P-TEST-INT]` (OrderApiTest) data sheet and `[P-TEST-SUITE]` | the new test case `TC-28`: framework errors and an unexpected failure are problem answers | `TC-17` … `TC-24` | plus `TC-28` | TC-28, FT-10 |
| 4 | `### Spec coverage` | a row for `FT-10` | none | `FT-10` → `TC-28` (integration) | FT-10, TC-28 |
