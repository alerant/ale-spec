# Development Roadmap

**Status:** `Done`

## Open questions

_As an answer the number and the letter are enough; `ok` = the proposal, `all ok` = the proposal for every open question._

_No open question. OQ-M1-1 and OQ-M1-2 of the LLD (section 8) are decisions of the spec of cycle 02 (`connect-m2`), recorded in its entry below._

## Removal items

_The removal of the temporary structures (compatibility version, feature flag) — the row is added by the `02` of the creating cycle when the spec closes; the "Removing cycle" cell is filled in by `01` when it schedules it, and after the removing cycle closes it gets a `✅`. While there is no item, the table is empty._

| TMP | Created by | What | Removal criterion | Deadline | Removing cycle |
|---|---|---|---|---|---|
| TMP-01 | cycle-01 | Every valid order saved as `ACCEPTED` without a price, M2 not called (stand-in for the eligibility decision) | M1 asks M2 for every new order and saves `ACCEPTED` or `REJECTED` by its answer; an order is never `ACCEPTED` without the M2 answer | — | |

## Cycle 01 — core ✅

**Behavior:** A client can save, get and list tariff change orders over `POST /api/v1/orders`, `GET /api/v1/orders/{orderId}` and `GET /api/v1/orders?customerId=`; input is validated (M1-R1) and a second order for the same line is refused (M1-R2). M2 is not called yet: every valid order is saved as `ACCEPTED` without a price (temporary).

**Affected components:** M1 order-service (`org.example.tariffchange.order`: `api`, `domain`, `store`); the in-memory order store.

**Prerequisite:** —

**Mock strategy:** None needed — M2 and M3 are not called in this cycle.

**Test criterion:** The five acceptance criteria hold, test rows M1-1-01 … M1-1-06 pass (unit and integration), and the cycle-1 e2e scenario (create / get / list) passes on devint:
  1. A valid order returns `201` with status `ACCEPTED` and id `ORD-0001`, `ORD-0002`, …
  2. A missing or wrong field returns `400` `VALIDATION_FAILED`.
  3. A second order for the same line returns `409` `DUPLICATE_ORDER`.
  4. Get by id returns the order; an unknown id returns `404`.
  5. List returns only that customer's orders, newest first.

**Design input:** `docs/test-LLD.md`, section 5, "Cycle 1 — Core" (rules in section 4, defaults in section 6, tests in section 7).

---

## Cycle 02 — connect-m2

**Behavior:** Creating an order now asks M2 whether the change is allowed: a not-allowed answer saves the order as `REJECTED` with M2's reasons (M1-R3), an allowed answer saves it as `ACCEPTED`, with the M3 price when `PRICING_SERVICE_URL` is set and `price: null` otherwise (M1-R4); M2 `422` is answered with `422` and nothing is saved (M1-R5); a missing M3 answer still gives `ACCEPTED` with `price: null` (M1-R6); a missing M2 answer follows the decision of OQ-M1-1 (M1-R7). After merge, on devint M1 calls the real M2 (the first real integration).

**Affected components:** M1 order-service (`client`, `domain`, `api`); configuration `ELIGIBILITY_SERVICE_URL`, `ELIGIBILITY_SERVICE_TIMEOUT_MS`, `PRICING_SERVICE_URL`, `PRICING_SERVICE_TIMEOUT_MS`; the mock files `mocks/eligibility-service/` and `mocks/pricing-service/`; the e2e scenarios S1–S4 in `e2e/`; the devint deployment configuration.

**Prerequisite:** Cycle 01

**Mock strategy:** The development and the integration tests run against the mock files of `mocks/` loaded into an in-process WireMock (no container): the M2 mock answers per the HLD built-in lines (`…001` and `…004` allowed, `…002` and `…003` not allowed, `…006` slow, `…007` error); the M3 mock gives a price for every tariff pair. Only the devint e2e run (S1–S4, after merge) uses the real M2, and the real M3 only if it is deployed.

**Test criterion:** The four acceptance criteria hold, test rows M1-2-01 … M1-2-07 and e2e scenarios S1–S4 pass:
  1. `999000002` → `MEDIUM`: `REJECTED` with "Contract is still running".
  2. `999000001` → `LARGE`: `ACCEPTED`; with M3 configured the price is 79.00 / +30.00, without M3 (or if M3 fails) `price: null`.
  3. M2 fails, is slow or is not reachable (`999000007`, `999000006`, mock stopped): as decided for OQ-M1-1.
  4. On devint M1 calls the real M2; S1–S4 pass after merge.

**Open decision (for the spec):** OQ-M1-1 — M2 does not answer (error or too slow): refuse with `503`, or save the order somehow? The LLD says to decide it in this cycle. OQ-M1-2 (the M2 mock for `999000099` after OQ-M2-1) stays open in the LLD and is not part of this cycle's scope unless M2 decides it.

**Design input:** `docs/test-LLD.md`, section 5, "Cycle 2 — Connect to M2 (and M3 if there)" (rules M1-R3 … M1-R7 in section 4, calls and mocks in section 3, tests in section 7, open questions in section 8).

---

## Cycle 03 — cancel

**Behavior:** `POST /api/v1/orders/{orderId}/cancel` turns an `ACCEPTED` order into `CANCELLED` (`200`); any other order (`REJECTED` or already cancelled) gets `409`. A cancelled order no longer blocks the same line (R-3), so a new order for it is accepted again. A small feature; it may be interrupted by a bug fix and resumed afterwards.

**Affected components:** M1 order-service (`api`, `domain`, `store`).

**Prerequisite:** Cycle 01

**Mock strategy:** None needed for cancel itself; the cycle depends only on the core of cycle 01 and is independent of cycle 02 (the order of cycles 02 and 03 is free after cycle 01).

**Test criterion:** The three acceptance criteria hold and test rows M1-3-01 … M1-3-03 pass:
  1. Cancel an `ACCEPTED` order → `200`, status `CANCELLED`.
  2. Cancel a `REJECTED` or already cancelled order → `409`.
  3. After a cancel, a new order for the same line is accepted again.

**Design input:** `docs/test-LLD.md`, section 5, "Cycle 3 — Cancel an order".

---

## Not a cycle

The "Later" item of LLD section 5 — reason codes (copy M2's `reasonCodes` into the order next to `reasons`, `[]` if M2 sends none; HLD 4.5, step 2) — is deliberately not a cycle and not in this roadmap; it is waiting in the LLD.
