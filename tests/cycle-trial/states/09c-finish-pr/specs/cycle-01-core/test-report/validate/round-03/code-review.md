# Code review — cycle-01-core, round 3

**Review state:** finished
**Round:** 3 — full round
**What it reviewed:** the complete diff (`main...feature/cycle-01-core` worktree) — 29 files of the code of the cycle; 9 framework files and 111 design, generated or lock files left out

## Summary

The round adds the framework-error mapping, the debug address on `127.0.0.1` and the new integration test for framework errors, and the code matches the spec and the plan: the create, get and list endpoints, the input rules, the duplicate rule, the id counter and the layer rules hold, and every new or modified test asserts on responses or state, so none is an empty body. No blocking problem was found; two Suggested items remain (a `405` answer without the `Allow` header, and a README list of result lines that omits three codes), and one round-1 Nice to have is still in the code. The whole diff was read: the 29 code files in full, while the 9 framework files and the 111 design, generated or lock files were left out, as the summary line states. The round-1 Nice to have items that were consciously left open are not re-raised here.

## Items of the previous round

_(not applicable — full round)_

## Must fix

None.

## Suggested

- **SG-07** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:46` — The `405` answer for an unsupported method no longer carries the `Allow` header. Spring's default handler set it, but the catch-all `fallback` now replaces that answer without it, and RFC 9110 requires `Allow` in every `405` response. Set the header from the exception's supported methods when the exception is an `HttpRequestMethodNotSupportedException`, and assert it in the `405` case of `frameworkErrorsUseProblemFormat`. Non-blocking: the status, the code and the body are correct.
- **SG-08** — `README.md:36` — The list of result lines names six codes, but the handler also logs `METHOD_NOT_ALLOWED`, `NOT_FOUND` and `INTERNAL_ERROR` at INFO (the last one also at ERROR, with the cause). The README is incomplete; add the three codes, or say that framework errors are logged too.

## Nice to have

- **NH-08** — `src/main/java/org/example/tariffchange/order/store/OrderStore.java:44` — Still open from round 1 (round 1 NH-01; renumbered here because the id NH-01 was reused in round 2): `findByCustomerNewestFirst` inserts at index 0 of an `ArrayList` for every match, which is quadratic in the number of orders. The brief lists it as handled, but the line is unchanged. Iterating the map in reverse, or using a `Deque`, gives the same result in linear time. Not blocking.
- **NH-09** — `specs/cycle-01-core/plan.md:359` — In the change details of `[P-API]`, point 4 lists the `ValidationException` and `DuplicateOrderException` handlers twice, once before and once after the `OrderNotFoundException` case. Remove the duplicate pair so the plan describes the handlers once.
