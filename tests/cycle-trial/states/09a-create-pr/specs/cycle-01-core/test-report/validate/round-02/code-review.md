# Code review — cycle-01-core, round 2

**Review state:** finished
**Round:** 2 — quick round
**What it reviewed:** the open items of the previous round (`round-01/code-review.md`) and the diff of the fix (4 files of the code of the cycle, base `82d51477dc1a`; 0 framework files and 2 design/generated/lock files left out)

## Summary

The fix closes the spotless failure, the extra-field test, the Javadoc gap and the debug-port exposure, and the framework and unexpected errors now use the problem format with a status, a code and a detail. Two points remain: the code names for those new cases are not in the spec (MF-03), and the `INTERNAL_ERROR` branch has no test. The diff of the fix (4 files) was read in full; the complete diff was not re-reviewed, as the quick round requires.

## Items of the previous round

- **MF-01** — closed: every framework error (the unsupported method, the unknown path) and the unexpected-error case now go through `ApiExceptionHandler.fallback` and answer `application/problem+json` with `status`, `code` and `detail`; the new test `frameworkErrorsUseProblemFormat` asserts this for the 405 and the 404 answers. The code names chosen for these cases are a new open point, see MF-03.
- **MF-02** — closed: `mvn -q spotless:check` was run on the current tree and exits 0, so the `verify` phase no longer fails at the format check.
- **SG-01** — closed: the `M1-1-02` test now sends a `POST` with the extra field `note` and expects `201` with `ORD-0002` (`OrderApiTest.java:159-163`).
- **SG-02** — closed: the `ValidationException` Javadoc now names the non-object body as a case of the exception.
- **SG-03** — closed: the README debug example binds JDWP to `address=127.0.0.1:5005`. The plan still shows the old `*:5005` text, see SG-06.

## Must fix

- **MF-03** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:43` — The code values `NOT_FOUND`, `METHOD_NOT_ALLOWED` and `INTERNAL_ERROR`, and the rule that the code is the generic HTTP status name, are not in `spec.md`. FT-05 names only `ORDER_NOT_FOUND` as the extension beyond the HLD. The previous round asked that a code not named by HLD section 4 be added to the spec first (a drift), not invented in the code. The HLD is a Confluence page and is not in the repo, so this reviewer cannot confirm the names there. Fix: either confirm in the HLD that these codes exist and record that in `spec.md`, or extend `spec.md` with the three codes and their rule before the code is kept as it is.

## Suggested

- **SG-04** — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java:166` — The new test covers the 405 and the 404 answers, but no test reaches the `INTERNAL_ERROR` branch of `fallback` (the 500 answer with the fixed detail). That branch is new and unproven. Add one test that makes a controller or service throw an unexpected `RuntimeException` (for example with a mock bean) and expects `500`, `INTERNAL_ERROR`, `Unexpected error`.
- **SG-05** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:42` — For an `ErrorResponse`, the `detail` is the raw `e.getMessage()`. For a body that is not readable JSON, that message can carry the parser's own text (the position and a part of the body). Before this fix Spring's default answers did not expose it. Use a fixed or generic `detail` for the framework errors that come from the parser, or keep the message only for the status and method cases.
- **SG-06** — `specs/cycle-01-core/plan.md:392` — The plan's change details still give the debug start with `address=*:5005`, while the README now shows `address=127.0.0.1:5005`. The plan and the README disagree; align the plan text with the README.

## Nice to have

- **NH-01** — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java:42` — `HttpStatus.resolve(error.getStatusCode().value())` is called twice in the same condition and body. Store the resolved value in one local variable and use it in both places.
