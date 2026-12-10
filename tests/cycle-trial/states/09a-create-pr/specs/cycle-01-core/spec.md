# Cycle 01: core

**Status:** `Done`
**Reference implementation:** —
**Gate:** `analyze-gate-check --paths-only, --temp-only — PASS (2026-12-10)`

## Objective

M1 order-service lets a client save a tariff change order for a phone line, read it back by id, and list a customer's orders. The input is validated and a second order for the same line is refused. This cycle builds the core without any outgoing call: M2 and M3 are not called, so every valid order is saved as `ACCEPTED` without a price (a temporary behavior, see `Temporary structures`).

## Architecture / flow description

M1 is a single synchronous service. Orders are kept in memory only (a map); they are lost when the service restarts.

```mermaid
graph LR
  C["Client<br/>(M4 or direct call)"] -->|"① HTTP /api/v1/orders"| API["api<br/>REST endpoints"]
  API -->|"②"| D["domain<br/>validation, duplicate rule"]
  D -->|"③"| S["store<br/>orders in memory"]
```

Creating an order:

```mermaid
sequenceDiagram
  participant C as Client
  participant M1 as M1 order-service
  C->>M1: ① POST /api/v1/orders (customerId, phoneNumber, targetTariff)
  M1->>M1: ② validate the three fields (M1-R1)
  alt a field is missing or has a wrong format
    M1-->>C: ③ 400 VALIDATION_FAILED
  else the line already has an ACCEPTED order (M1-R2)
    M1-->>C: ③ 409 DUPLICATE_ORDER
  else valid and new line
    M1->>M1: ④ assign the next id ORD-nnnn, save as ACCEPTED
    M1-->>C: ⑤ 201 the saved order
  end
```

## Components and behavior

### Order

An order has these fields (the contract of IF-3 in the HLD, as far as this cycle fills it):

| Field | Type | Content in this cycle |
|---|---|---|
| `orderId` | string | `ORD-` + a 4-digit counter, starting at `ORD-0001` |
| `customerId` | string | as given in the request |
| `phoneNumber` | string | as given in the request |
| `targetTariff` | string | as given in the request |
| `status` | string | always `ACCEPTED` (temporary, TMP-01) |
| `reasons` | array of strings | always `[]` |
| `price` | object or `null` | always `null` (no price in this cycle) |
| `createdAt` | string | the creation time, ISO-8601 in UTC (for example `2026-12-08T13:00:00Z`) |

Example of a saved order:

```json
{
  "orderId": "ORD-0001",
  "customerId": "C-1001",
  "phoneNumber": "999000001",
  "targetTariff": "LARGE",
  "status": "ACCEPTED",
  "reasons": [],
  "price": null,
  "createdAt": "2026-12-08T13:00:00Z"
}
```

The `price` field is present and `null`. Other values of `status` (`REJECTED`, `CANCELLED`) and the price object come in later cycles.

### Input rules (R-1, M1-R1)

| Field | Rule |
|---|---|
| `customerId` | required; `C-` followed by exactly 4 digits (for example `C-1001`) |
| `phoneNumber` | required; exactly 9 digits (for example `999000001`) |
| `targetTariff` | required; exactly one of `SMALL`, `MEDIUM`, `LARGE` |

M1 checks only the format of the tariff; whether the change is allowed is decided by M2 in a later cycle. The comparison is exact: no trimming of spaces and no case folding (`large` is wrong). Fields that are not listed are ignored.

### `POST /api/v1/orders`

Request body:

```json
{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }
```

| Situation | Answer |
|---|---|
| Valid input, the line has no `ACCEPTED` order | `201` and the saved order (status `ACCEPTED`) |
| A field is missing, `null`, not a string, or has a wrong format; or the body is not a JSON object | `400`, code `VALIDATION_FAILED`; nothing is saved |
| The line already has an `ACCEPTED` order (R-3, M1-R2) | `409`, code `DUPLICATE_ORDER`; nothing is saved, the existing order is unchanged |

- The validation runs first, then the duplicate check: an invalid request for an existing line gets `400`.
- A line is identified by the pair `customerId` + `phoneNumber`.
- The order id counter advances only when an order is saved: a `400` or `409` answer does not use up an id.
- The request does not depend on any other service: with M2 and M3 not configured or not reachable, a valid order is saved and answered with `201`.

### `GET /api/v1/orders/{orderId}`

| Situation | Answer |
|---|---|
| The order exists | `200` and the order, the same content as returned at creation |
| No order has that id (including a malformed id) | `404`, code `ORDER_NOT_FOUND` |

### `GET /api/v1/orders?customerId=`

| Situation | Answer |
|---|---|
| `customerId` is a valid id (format as above) | `200` and an array of that customer's orders only, newest first; `[]` if the customer has none |
| `customerId` is missing or has a wrong format | `400`, code `VALIDATION_FAILED` |

"Newest first" is the reverse order of creation (the latest saved order first), which also holds when two orders carry the same `createdAt`. There is no paging: the whole list is returned.

### Error response

Every error answer is `application/problem+json` with the fields `status`, `code` and `detail` (HLD section 4). `detail` is a human-readable text; for `VALIDATION_FAILED` it names the offending field. The exact wording is not part of the contract; `status` and `code` are.

```json
{ "status": 400, "code": "VALIDATION_FAILED", "detail": "phoneNumber must be 9 digits" }
```

```json
{ "status": 409, "code": "DUPLICATE_ORDER", "detail": "The line already has an ACCEPTED order" }
```

```json
{ "status": 404, "code": "ORDER_NOT_FOUND", "detail": "Order ORD-0099 not found" }
```

### Storage

Orders live in an in-memory map and are lost on restart. There is no database and no file. Two identical requests arriving at the same moment, paging and retries are not handled.

No existing component can serve as a model for the project structure and build system of the service: **the fundamental technology decisions are to be clarified in the plan phase.**

## Out of scope

- Calling M2 (eligibility) and M3 (pricing): the `REJECTED` status, reasons and price come in cycle 02.
- The `503` and `422` answers of the create call (cycle 02).
- Cancelling an order and the `CANCELLED` status (cycle 03).
- Reason codes in the order (`reasonCodes`): deliberately not planned in this roadmap.
- Persistence, paging, retries, handling of simultaneous identical requests, authentication.
- Checking that a tariff or a line exists: M2 decides that later.
- The mock files for M2 and M3 and the end-to-end scenarios S1–S4 (cycle 02).

## Referenced files

- [test-LLD.md](../../docs/test-LLD.md) — the module LLD (mirror of the master copy): section 2 (API), section 4 (rules M1-R1, M1-R2), section 5 "Cycle 1 — Core" (acceptance criteria), section 6 (defaults), section 7 (tests).
- [cycle-design-input.md](./cycle-design-input.md) — the design input of this cycle.
- Confluence pages applied (the master copies; the HLD is read together with the LLD): "Tariff change — System HLD", page `5308418`, version 4 (0.11); "M1 order-service — LLD", page `5537793`, version 2 (0.8). Rules used: IF-3, R-1, R-3, the error format of section 4, the engineering rules of section 7.1. No company knowledge base is configured in the project.

## Test specification

Test cases carry the ids of the LLD test rows `M1-1-01 … M1-1-06`. Test data: the lines of the HLD built-in data (`C-1001` with `999000001` … `999000004`) serve as ordinary input values; in this cycle M1 knows nothing about them.

The service state is empty at the start of each case (no order saved), unless the case says otherwise.

### M1-1-01 — a valid order is created

**Verifies:** a valid request is answered `201` with a complete order in status `ACCEPTED`, no reasons, no price, and the id `ORD-0001`; the answer does not depend on any other service. **Proves:** DoD-01, DoD-02.

1. `POST` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`.
2. The body has `orderId` `ORD-0001`, the three input values unchanged, `status` `ACCEPTED`, `reasons` `[]`, `price` `null` and a `createdAt` in ISO-8601 UTC.
3. The same with M2 and M3 not configured and not reachable gives the same answer (nothing outgoing is attempted).

### M1-1-01b — ids are consecutive and only saved orders use them

**Verifies:** ids run `ORD-0001`, `ORD-0002`, … in the order of saving, and a refused request does not use up an id. **Proves:** DoD-03.

1. Create the order of M1-1-01 → `ORD-0001`.
2. `POST` an order for `C-1001` / `999000004` / `SMALL` → `201`, `orderId` `ORD-0002`.
3. `POST` an invalid request (`phoneNumber` `"12345"`) → `400`.
4. `POST` a duplicate of the line `C-1001` / `999000001` → `409`.
5. `POST` an order for `C-1001` / `999000003` / `MEDIUM` → `201`, `orderId` `ORD-0003` (steps 3 and 4 did not use up an id).

### M1-1-02 — a missing or wrong field is refused

**Verifies:** each missing or malformed input is answered `400` with code `VALIDATION_FAILED` in `application/problem+json`, and nothing is saved. **Proves:** DoD-04.

Every row is sent with the other two fields valid (`C-1001`, `999000001`, `LARGE`) unless the row says otherwise; each gives `400` `VALIDATION_FAILED`:

| Case | Input |
|---|---|
| `customerId` missing | field absent |
| `phoneNumber` missing | field absent |
| `targetTariff` missing | field absent |
| `customerId` is `null` | `"customerId": null` |
| `customerId` is not a string | `"customerId": 1001` |
| `customerId` wrong prefix | `"c-1001"`, `"X-1001"` |
| `customerId` wrong digit count | `"C-100"`, `"C-10012"` |
| `customerId` has non-digits | `"C-10A1"` |
| `phoneNumber` too short | `"99900000"` |
| `phoneNumber` too long | `"9990000011"` |
| `phoneNumber` has non-digits | `"99900000A"` |
| `phoneNumber` is a number | `"phoneNumber": 999000001` |
| `targetTariff` not a tariff | `"HUGE"` |
| `targetTariff` wrong case | `"large"` |
| `targetTariff` has spaces | `" LARGE"` |
| empty JSON object | `{}` |
| body is not a JSON object | `[]`, and text that is not JSON |

After the cases, a valid request is answered `201` with `orderId` `ORD-0001`: no refused request saved an order or used up an id. The `detail` of the `400` for a wrong `phoneNumber` names `phoneNumber`.

### M1-1-03 — a second order for the same line is refused

**Verifies:** an order for a line that already has an `ACCEPTED` order is answered `409` `DUPLICATE_ORDER` and changes nothing, and the line is identified by customer and phone number together. **Proves:** DoD-05.

1. `POST` `C-1001` / `999000001` / `LARGE` → `201`, `ORD-0001`.
2. `POST` `C-1001` / `999000001` / `LARGE` again → `409`, code `DUPLICATE_ORDER`, `application/problem+json`.
3. `POST` `C-1001` / `999000001` / `SMALL` (another tariff, same line) → `409` `DUPLICATE_ORDER`.
4. `GET /api/v1/orders/ORD-0001` → still the original order; `GET /api/v1/orders?customerId=C-1001` returns exactly one order.
5. `POST` `C-1001` / `999000002` / `LARGE` (another phone) → `201`.
6. `POST` `C-1002` / `999000001` / `LARGE` (another customer, same phone) → `201`.
7. `POST` an invalid request for the existing line (`C-1001` / `999000001` / `HUGE`) → `400` `VALIDATION_FAILED`, not `409`.

### M1-1-04 — get by id returns the order

**Verifies:** an order is returned by its id with the same content as at creation. **Proves:** DoD-06.

1. Create the order `C-1001` / `999000001` / `LARGE` → `201`, keep the body.
2. `GET /api/v1/orders/ORD-0001` → `200`, a body equal to the one kept in step 1 (including `createdAt`).

### M1-1-05 — an unknown id is answered 404

**Verifies:** an id that no order has is answered `404` `ORDER_NOT_FOUND` and nothing else is returned. **Proves:** DoD-07.

1. With no order saved, `GET /api/v1/orders/ORD-0001` → `404`, code `ORDER_NOT_FOUND`, `application/problem+json`.
2. After creating `ORD-0001`, `GET /api/v1/orders/ORD-0002` → `404` `ORDER_NOT_FOUND`.
3. `GET /api/v1/orders/abc` (a malformed id) → `404` `ORDER_NOT_FOUND`.

### M1-1-06 — the list holds only the customer's orders, newest first

**Verifies:** the list contains exactly the orders of the asked customer, in reverse order of creation; an empty or invalid query is handled as specified. **Proves:** DoD-08, DoD-09.

1. Create, in this order: `C-1001` / `999000001` / `LARGE` (`ORD-0001`), `C-1002` / `999000005` / `SMALL` (`ORD-0002`), `C-1001` / `999000004` / `SMALL` (`ORD-0003`), `C-1001` / `999000002` / `MEDIUM` (`ORD-0004`).
2. `GET /api/v1/orders?customerId=C-1001` → `200`, three orders in the order `ORD-0004`, `ORD-0003`, `ORD-0001`; `ORD-0002` is not in the list.
3. `GET /api/v1/orders?customerId=C-1002` → `200`, one order, `ORD-0002`.
4. `GET /api/v1/orders?customerId=C-3333` (a valid id, no orders) → `200`, `[]`.
5. `GET /api/v1/orders` (no `customerId`) → `400` `VALIDATION_FAILED`.
6. `GET /api/v1/orders?customerId=1001` (wrong format) → `400` `VALIDATION_FAILED`.
7. Orders saved within the same clock instant are still returned newest first (the latest saved first).

### End-to-end scenario of cycle 1 (create / get / list)

**Verifies:** on the deployed service the three endpoints work together: an order is created, read back by id, and found in the customer's list. **Proves:** DoD-10.

1. `POST` `C-1001` / `999000001` / `LARGE` → `201` `ACCEPTED`, or `409` `DUPLICATE_ORDER` if an earlier run already saved the line (the deployed service keeps its state between runs).
2. `GET /api/v1/orders/{orderId}` of the order of that line → `200`, the same order. If step 1 gave `409`, the id is taken from the list of step 3.
3. `GET /api/v1/orders?customerId=C-1001` → `200`, contains the order of that line.

### Regression

The cycle builds the first feature of the service: there is no earlier behavior to protect, so no regression check applies. From cycle 02 on, the cases of this cycle are the regression base of the create, get and list behavior.

### Recurring test expectations and invalidated items

`specs/test-conventions.md` holds no recurring item that this cycle takes on, and no baseline item is invalidated.

## Assumptions (to approve)

Approved in the test run of the framework as part of "approve the spec as written".

- [x] FT-01 — A line is identified by the pair `customerId` + `phoneNumber` — the HLD describes a line as a customer's phone number, and the duplicate rule must not tie two customers together.
- [x] FT-02 — `GET /api/v1/orders` without `customerId`, or with a `customerId` of wrong format, is answered `400` `VALIDATION_FAILED`; a valid id without orders gives `200` and `[]` — the LLD and the HLD do not describe these cases; the R-1 format applies to the query parameter as well.
- [x] FT-03 — The id counter advances only for a saved order; `400` and `409` answers do not use up an id — gap-free ids are the easier rule to state and to verify.
- [x] FT-04 — "Newest first" is the reverse order of saving; it also decides between orders with the same `createdAt` — a timestamp with second precision is not a reliable sort key on its own.
- [x] FT-05 — Errors use the `application/problem+json` format of HLD section 4 with `status`, `code`, `detail`; a malformed or unknown order id gives `404` `ORDER_NOT_FOUND` (the code named in HLD section 4.3) — the HLD gives the format and the code; the malformed-id case is the only extension.
- [x] FT-06 — A body that is not a JSON object, or a field of the wrong JSON type, is answered `400` `VALIDATION_FAILED`; unknown extra fields are ignored — the HLD rule for every consumer is to ignore unknown fields.
- [x] FT-07 — The format checks are exact: no trimming, no case folding — "only the format" of R-1 is read literally.
- [x] FT-08 — The test rows `M1-1-01 … M1-1-06` of the LLD are assigned to the cases above (`M1-1-01` also covers the independence from M2 and M3; the id sequence case is `M1-1-01b`) — the LLD gives only the range of the rows, not their content.
- [x] FT-09 — The end-to-end scenario tolerates a `409` from an earlier run, like step S1 of the HLD scenario — the deployed service keeps its in-memory state between runs.
- [x] FT-10 — An error answered by the framework (unsupported method, unknown path, unreadable body, unsupported media type) is a problem answer with the HTTP status name in upper case with underscores as `code` (`NOT_FOUND`, `METHOD_NOT_ALLOWED`, `UNSUPPORTED_MEDIA_TYPE`); an unexpected failure is `500` with code `INTERNAL_ERROR` and a fixed `detail` that carries no internal text — `status` and `code` are the contract, the wording of `detail` is not (drift-01).

## Risks

- The in-memory store loses every order on restart, and two identical requests at the same moment may both be saved (accepted POC limitation, LLD section 6).
- The 4-digit id counter ends at `ORD-9999`; the behavior beyond it is not defined (accepted POC limitation).
- The temporary behavior of TMP-01 (every valid order is `ACCEPTED`, M2 is not asked) is wrong for the business until cycle 02: this version must not be treated as a finished product. Cycle 02 replaces it and changes the meaning of an accepted order; the removal item is registered in the roadmap.
- The build system is built in this cycle (the project has none yet): the test commands and the versioning command of the project are created together with the first code, which makes the first cycle larger than a feature-only cycle.

## Temporary structures

The type `compatibility version` is the nearest of the two allowed types: it marks the stand-in behavior kept until the real one arrives; no switch exists, so it is not a feature flag.

| TMP | Type | What it keeps / what is behind it | Removal criterion | Deadline |
|---|---|---|---|---|
| TMP-01 | `compatibility version` | Every valid order is saved as `ACCEPTED` without a price and M2 is not called (stand-in for the eligibility decision) | M1 asks M2 for every new order and saves `ACCEPTED` or `REJECTED` by its answer (M1-R3, M1-R4); an order is never `ACCEPTED` without the M2 answer. Planned for cycle 02 (`connect-m2`) | — |

The live version has its own DoD item: DoD-02 (the order is saved without any outgoing call).

## Definition of done

- [x] **DoD-01** — A valid request to `POST /api/v1/orders` is answered `201` with a body that has `orderId` `ORD-0001` (for the first order), the input values unchanged, `status` `ACCEPTED`, `reasons` `[]`, `price` `null` and `createdAt` in ISO-8601 UTC (AC1).
      · _evidence:_ `M1-1-01`
- [x] **DoD-02** — With M2 and M3 neither configured nor reachable, a valid request is still answered `201` `ACCEPTED` (TMP-01).
      · _evidence:_ `M1-1-01`
- [x] **DoD-03** — Saved orders get the ids `ORD-0001`, `ORD-0002`, `ORD-0003`, … in the order of saving; a `400` or `409` answer does not use up an id (AC1).
      · _evidence:_ `M1-1-01b`
- [x] **DoD-04** — Every input of the case table of `M1-1-02` (missing, `null`, wrong type, wrong format, non-object body) is answered `400` with code `VALIDATION_FAILED` and `application/problem+json`, and nothing is saved (AC2).
      · _evidence:_ `M1-1-02`
- [x] **DoD-05** — A second request for a line that has an `ACCEPTED` order is answered `409` with code `DUPLICATE_ORDER`, the first order stays unchanged, and an order for another phone number or another customer is accepted; the validation is checked before the duplicate rule (AC3).
      · _evidence:_ `M1-1-03`
- [x] **DoD-06** — `GET /api/v1/orders/{orderId}` of an existing order returns `200` and the order with the same content as at creation (AC4).
      · _evidence:_ `M1-1-04`
- [x] **DoD-07** — `GET /api/v1/orders/{orderId}` of an unknown or malformed id returns `404` with code `ORDER_NOT_FOUND` (AC4).
      · _evidence:_ `M1-1-05`
- [x] **DoD-08** — `GET /api/v1/orders?customerId=C-1001` returns `200` with only that customer's orders, newest first, also for orders created within the same clock instant (AC5).
      · _evidence:_ `M1-1-06`
- [x] **DoD-09** — `GET /api/v1/orders` returns `200` and `[]` for a valid customer id without orders, and `400` `VALIDATION_FAILED` for a missing or malformed `customerId` (AC5, FT-02).
      · _evidence:_ `M1-1-06`
- [ ] **DoD-10** — On the deployed service the end-to-end scenario passes: create the order of a line (`201` `ACCEPTED`, or `409` `DUPLICATE_ORDER` from an earlier run), get it by id (`200`), and find it in the customer's list [outside the cycle: the post-merge pipeline runs the end-to-end tests against the deployed service].
      · _evidence:_ `manual: the end-to-end scenario of the post-merge pipeline`

## Changes

| drift | reason category | what changed | approved by | date | drift file |
|---|---|---|---|---|---|
| drift-01 | missed | the new assumption FT-10: framework errors and unexpected failures are problem answers with generic codes | non-interactive validation run (approved in advance) | 2026-12-10 | `spec-drift-01.md` |
