# M1 order-service — low-level design (LLD)

| | |
| --- | --- |
| Document | Module LLD, input for the SDD cycles of M1 |
| Version | 0.8 (draft, 7 Dec 2026) |
| Master copy | **Confluence:** [this LLD](https://alespec-edu.atlassian.net/wiki/spaces/dtdemo/pages/5537793) (space `dtdemo`, folder *Backend-services*). Copies in Git are mirrors; the SDD cycles read the Confluence page (HLD section 7.3) |
| Read with | [System HLD](https://alespec-edu.atlassian.net/wiki/spaces/dtdemo/pages/5308418) (Confluence) — story, contracts IF-1 to IF-3, rules R-1 to R-3, built-in data |
| Changelog | 0.8 — the integration tests run WireMock in-process, no container (HLD 0.11, section 6) · 0.7 — master copy in Confluence; the SDD cycles read this LLD and the HLD from there (HLD section 7.3) · 0.6 — knowledge base in Confluence; points to HLD section 7 for platform, process and definition of done · 0.5 — two cycles plus a small third feature; first integration in cycle 2; reason codes moved to later · 0.4 — M3 optional (called only if configured); no tariff pass-through · 0.3 — simplified features · 0.2 — three cycles · 0.1 — first version |

> **This module answers:** "Save my tariff change request and show it to me later." It asks M2 whether the change is allowed, and M3 what it costs if M3 is there.

**Required module.** The HLD wins for contracts and data; the **company knowledge base in Confluence** wins for coding rules; otherwise the defaults below apply. Engineering rules, platform, development process and the definition of done are in **HLD section 7** and apply to every cycle.

---

## 1. What it does

1. Receives an order: customer, phone number, target tariff.
2. Checks the input and that the line has no accepted order yet.
3. Asks **M2**: allowed? If not → saves the order as `REJECTED` with the reasons.
4. If allowed → saves the order as `ACCEPTED`. **Only if M3 is configured**, it first asks M3 for the price.
5. Lists and returns saved orders.

Orders are kept **in memory** only.

## 2. API (IF-3 in the HLD)

| Endpoint | Answer | From cycle |
| --- | --- | --- |
| `POST /api/v1/orders` | `201` order · `400` · `409` · (cycle 2) `422`, `503` | 1 |
| `GET /api/v1/orders/{orderId}` | `200` · `404` | 1 |
| `GET /api/v1/orders?customerId=` | `200`, newest first | 1 |

## 3. What it calls

| Calls | Needed? | Configuration | Local mock |
| --- | --- | --- | --- |
| M2 eligibility-service (IF-1) | **Yes** | `ELIGIBILITY_SERVICE_URL` (`http://localhost:9002`), `ELIGIBILITY_SERVICE_TIMEOUT_MS` | `mocks/eligibility-service/` |
| M3 pricing-service (IF-2) | **No** — empty URL = not called | `PRICING_SERVICE_URL` (empty by default; locally `http://localhost:9003`), `PRICING_SERVICE_TIMEOUT_MS` | `mocks/pricing-service/` |

The repo starts with mock files (by hand with `docker compose up`; the tests load the same files into an in-process WireMock): the M2 mock answers per the HLD built-in lines (`…001` and `…004` allowed, `…002` and `…003` not allowed), plus `…006` slow and `…007` error. The M3 mock gives a price for every tariff pair.

## 4. Rules

| ID | Rule |
| --- | --- |
| M1-R1 | All fields required, formats per R-1 → otherwise `400` |
| M1-R2 | The line already has an `ACCEPTED` order (R-3) → `409` `DUPLICATE_ORDER`. Checked before calling M2 |
| M1-R3 | M2 says not allowed → save `REJECTED` with M2's reasons. M3 is not called |
| M1-R4 | M2 says allowed → save `ACCEPTED`. If `PRICING_SERVICE_URL` is set, ask M3 first (current tariff from M2's answer) and add the price; otherwise `price: null` |
| M1-R5 | M2 says `422` → answer `422`, save nothing |
| M1-R6 | M3 is configured but does not answer → still `ACCEPTED`, with `price: null` |
| M1-R7 | M2 does not answer → **open, OQ-M1-1** |

## 5. Cycles

### Cycle 1 — Core

Save, get and list orders; M1-R1, M1-R2. **M2 is not called yet**: every valid order is saved as `ACCEPTED` without a price (temporary).

| # | Acceptance criterion |
| --- | --- |
| AC1 | A valid order returns `201` with status `ACCEPTED` and id `ORD-0001`, `ORD-0002`, … |
| AC2 | A missing or wrong field returns `400` `VALIDATION_FAILED` |
| AC3 | A second order for the same line returns `409` `DUPLICATE_ORDER` |
| AC4 | Get by id returns the order; unknown id → `404` |
| AC5 | List returns only that customer's orders, newest first |

Test rows: M1-1-01 … M1-1-06.

### Cycle 2 — Connect to M2 (and M3 if there)

M1-R3 to M1-R7, built against the mocks. After merge, on devint `ELIGIBILITY_SERVICE_URL` points at the **real M2** (the first real integration) and `PRICING_SERVICE_URL` points at M3 only if M3 is deployed. Add the end-to-end scenario S1–S4 (HLD section 9) to `e2e/`.

| # | Acceptance criterion |
| --- | --- |
| AC1 | `999000002` → `MEDIUM`: `REJECTED` with "Contract is still running" |
| AC2 | `999000001` → `LARGE`: `ACCEPTED`; with M3 configured the price is 79.00 / +30.00, without M3 (or if M3 fails) `price: null` |
| AC3 | M2 fails, is slow or is not reachable (`999000007`, `999000006`, mock stopped): as decided for **OQ-M1-1** |
| AC4 | On devint M1 calls the real M2; S1–S4 pass after merge |

Test rows: M1-2-01 … M1-2-07, plus S1–S4.

### Cycle 3 — Cancel an order

A small feature; it may be interrupted by a bug fix and resumed afterwards.

`POST /api/v1/orders/{orderId}/cancel`: an `ACCEPTED` order becomes `CANCELLED` (`200`); anything else → `409`. A cancelled order no longer blocks R-3.

| # | Acceptance criterion |
| --- | --- |
| AC1 | Cancel an `ACCEPTED` order → `200`, status `CANCELLED` |
| AC2 | Cancel a `REJECTED` or already cancelled order → `409` |
| AC3 | After a cancel, a new order for the same line is accepted again |

Test rows: M1-3-01 … M1-3-03.

### Later (not in these cycles) — Reason codes

Copy M2's `reasonCodes` into the order next to `reasons` (HLD 4.5, step 2); if M2 does not send them, use `[]`.

## 6. Defaults (when the spec asks)

| Question | Default |
| --- | --- |
| Storage | A map in memory |
| Order id | `ORD-` + 4-digit counter |
| Does M1 check that the tariff exists? | No, only the format; M2 decides |
| Status code for a saved `REJECTED` order | `201` |
| Two identical requests at the same time, paging, retries | Not handled |

## 7. Tests

| Level | What | Tools |
| --- | --- | --- |
| Unit | Input rules, duplicate rule, accept / reject, price on / off | JUnit 5, AssertJ |
| Integration | The API with M2 / M3 replaced by WireMock (files from `mocks/`), with and without `PRICING_SERVICE_URL` | `@SpringBootTest`, WireMock **in-process** (no container: the CI runner has none) |
| E2E (devint) | Cycle 1: create / get / list. From cycle 2: S1–S4 | Playwright API tests |

Every test name starts with its row id (`M1-1-03 second order for the same line returns 409`).

## 8. Open questions

| ID | Question |
| --- | --- |
| **OQ-M1-1** | M2 does not answer (error or too slow): refuse with `503`, or save the order somehow? Decide in cycle 2 |
| OQ-M1-2 | After M2 decides OQ-M2-1 (unknown line), update the M2 mock for `999000099` and handle the answer |

## 9. Technical notes

Package `org.example.tariffchange.order` (`api`, `domain`, `client`, `store`). Startup log: `order-service started version=<VERSION> pricing=<on|off>`.
