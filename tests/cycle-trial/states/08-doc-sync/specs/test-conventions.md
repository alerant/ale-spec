> **Last review:** cycle-01 · **Owner:** 08-doc-sync · **Not a runnable source** — the recipe is inlined into the spec.md/plan.md of the cycle by phase 02/03 (TC1/a).

# Test conventions — recurring expectations and recipes

## 0. Coordinates

_Every environment, access and parameter datum in one place (TC13). The recipes of section 1 reference these; they do not repeat them._

### Environments and endpoints

| Environment | Component | URL / port | Health endpoint |
|---|---|---|---|
| local | order-service | `http://localhost:8080`, port 8080 | `GET /health` answers `200` with the body `OK` |
| local | order-service, debug (only when started with the JDWP option of the README) | `127.0.0.1:5005` | not applicable |

### Test users, clients, secrets

| Environment | Name / identifier | Secret | Scope / role |
|---|---|---|---|
| local | none: the service has no authentication and no user | not applicable | not applicable |

### Parameters and env files

| Name | Value / pointer | Where we use it |
|---|---|---|
| `server.port` | `8080`, in `src/main/resources/application.yml` | the port of the service, R01 |
| `VERSION` file | `0.1.0` | `build.version` of `/actuator/info`, the startup line |
| `ELIGIBILITY_SERVICE_URL`, `PRICING_SERVICE_URL` | must be unset for the local runs: cycle 01 does not read them | the negative baseline of L01 |
| Java and Maven | Java 21, Maven 3.9.11 | building and running, R01 |
| input data | customer `C-1001`, phone numbers `999000001` to `999000004` | the input values of L01 to L07 |

## 1. Recipe register

### R01 — order-service started from the packaged jar on the developer machine

- **Where it is:** repository root (`pom.xml`, `src/`); the jar is built into `target/`.
- **Access:** `http://localhost:8080`; health `GET /health`.
- **Test users / parameters:** none; the service has no authentication. See block 0.
- **Startup:**
  ```bash
  mvn -q -DskipTests package
  (java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done
  ```
  Health check: the last command prints `OK` and ends. Port 8080 must be free before the start.
- **Example call:**
  ```bash
  curl -sS -i -X POST 'http://localhost:8080/api/v1/orders' -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'
  # Expected response: 201, body with "orderId":"ORD-0001" and "status":"ACCEPTED"
  ```
- **Shutdown / cleanup:**
  ```bash
  kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped
  ```
- **Prerequisite / order:** Java 21 and Maven 3.9.11; the first build downloads the dependencies from Maven Central. The unit and integration commands are in conventions.md, section Test execution, and are not repeated here.
- **Scope:** local
- **Inventory items:** —
- **Last run:** cycle-01

## 2. Local (mock-based) tests required in every round

**Mandatory report (TR3):** `target/surefire-reports/*.xml` — source: `conventions.md → ## Test reporting`

| ID | What it verifies | Recipe | Last run |
|---|---|---|---|
| L01 | a valid order is created as ACCEPTED with the id ORD-0001, and the answer does not depend on any other service | R01 | cycle-01 |
| L02 | the ids run in the order of saving, and a refused request does not use up an id | R01 | cycle-01 |
| L03 | each of the 20 invalid inputs is answered 400 VALIDATION_FAILED, and nothing is saved | R01 | cycle-01 |
| L04 | a second order for the same line is answered 409 DUPLICATE_ORDER; another phone or another customer is accepted; the validation comes before the duplicate rule | R01 | cycle-01 |
| L05 | an order read by its id has the same body that the creation returned | R01 | cycle-01 |
| L06 | an unknown or malformed order id is answered 404 ORDER_NOT_FOUND | R01 | cycle-01 |
| L07 | the list of a customer holds only that customer's orders, newest first; a customer without orders gets an empty list; a missing or malformed customerId is answered 400 VALIDATION_FAILED | R01 | cycle-01 |

### L01 — a valid order is created as ACCEPTED with the id ORD-0001

- **Goal:** a valid request is answered `201` with the complete order in status `ACCEPTED`, and the same answer holds when M2 and M3 are not configured.
- **Prerequisite:** `R01` runs, with an empty store (the service freshly started).
- **Steps:**
  1. Confirm that M2 and M3 are not configured: `printenv ELIGIBILITY_SERVICE_URL PRICING_SERVICE_URL; echo "exit=$?"`
  2. Read the state before: `curl -sS -i 'http://localhost:8080/api/v1/orders?customerId=C-1001'`
  3. Create the order: `curl -sS -i -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'`
  4. Read the stored order without the time: `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 | jq -c 'del(.createdAt)'`
  5. Check the time format: `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 | jq -r .createdAt | grep -cE '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$'`
  6. Count the saved orders and the result lines: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq length; grep -c 'ORDER_ACCEPTED' service.log`
- **Expected result:** step 1 prints only `exit=1`; step 2 gives `200` and `[]`; step 3 gives `201` with the `Content-Type: application/json` header and the body with `orderId` `ORD-0001`, `status` `ACCEPTED`, `reasons` `[]`, `price` `null` and a UTC `createdAt`; step 4 gives `{"orderId":"ORD-0001","customerId":"C-1001","phoneNumber":"999000001","targetTariff":"LARGE","status":"ACCEPTED","reasons":[],"price":null}`; step 5 gives `1`; step 6 gives `1` and `1` on two lines.

### L02 — the ids run in the order of saving, and a refused request does not use up an id

- **Goal:** the ids are consecutive in the order of saving, and a `400` and a `409` answer in between do not use up an id.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:**
  1. The first order: `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' | jq -r .orderId`
  2. An order for another line: the same call with `"phoneNumber": "999000004", "targetTariff": "SMALL"`.
  3. An invalid request: the same call with `"phoneNumber": "12345", "targetTariff": "LARGE"`, with `-i`.
  4. A duplicate of the first line: the body of step 1, with `-i`.
  5. The third order: the same call with `"phoneNumber": "999000003", "targetTariff": "MEDIUM"`.
  6. The list, newest first: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq -r '.[].orderId'`
  7. A fourth id does not exist: `curl -sS -i http://localhost:8080/api/v1/orders/ORD-0004`
- **Expected result:** step 1 `ORD-0001`; step 2 `ORD-0002`; step 3 `400` with body `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"}`; step 4 `409` with body `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"}`; step 5 `ORD-0003`; step 6 three lines `ORD-0003`, `ORD-0002`, `ORD-0001`; step 7 `404` with body `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0004 not found"}`.

### L03 — each of the 20 invalid inputs is answered 400 VALIDATION_FAILED, and nothing is saved

- **Goal:** each missing, null, wrongly typed, wrongly formatted or non-object input is refused with `400` `VALIDATION_FAILED` and a detail that names the field, and no refused request saves an order or uses up an id.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:** each step is the call `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '<body>'`, with the body below.
  1. body `{ "phoneNumber": "999000001", "targetTariff": "LARGE" }` (customerId missing).
  2. body `{ "customerId": "C-1001", "targetTariff": "LARGE" }` (phoneNumber missing).
  3. body `{ "customerId": "C-1001", "phoneNumber": "999000001" }` (targetTariff missing).
  4. body `{ "customerId": null, "phoneNumber": "999000001", "targetTariff": "LARGE" }` (customerId null).
  5. body `{ "customerId": 1001, "phoneNumber": "999000001", "targetTariff": "LARGE" }` (customerId a number).
  6. body `{ "customerId": "c-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` (lower-case prefix).
  7. body `{ "customerId": "X-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` (wrong prefix).
  8. body `{ "customerId": "C-100", "phoneNumber": "999000001", "targetTariff": "LARGE" }` (too few digits).
  9. body `{ "customerId": "C-10012", "phoneNumber": "999000001", "targetTariff": "LARGE" }` (too many digits).
  10. body `{ "customerId": "C-10A1", "phoneNumber": "999000001", "targetTariff": "LARGE" }` (a non-digit).
  11. body `{ "customerId": "C-1001", "phoneNumber": "99900000", "targetTariff": "LARGE" }` (phoneNumber too short).
  12. body `{ "customerId": "C-1001", "phoneNumber": "9990000011", "targetTariff": "LARGE" }` (phoneNumber too long).
  13. body `{ "customerId": "C-1001", "phoneNumber": "99900000A", "targetTariff": "LARGE" }` (phoneNumber with a non-digit).
  14. body `{ "customerId": "C-1001", "phoneNumber": 999000001, "targetTariff": "LARGE" }` (phoneNumber a number).
  15. body `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }` (targetTariff not a tariff).
  16. body `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "large" }` (wrong case).
  17. body `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": " LARGE" }` (with a space).
  18. body `{}` (empty object).
  19. body `[]` (a JSON array), sent as the text `[]`.
  20. body `this is not json` (not JSON).
  21. Negative control: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001'` → `200`, body `[]`.
  22. Negative control: the valid order `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`, `orderId` `ORD-0001`.
  23. Media type of an error: `curl -sS -o /dev/null -w '%{content_type}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{}'` → `application/problem+json`.
- **Expected result:** steps 1 to 20 give `400` with the code `VALIDATION_FAILED` and these details in order: `customerId is required`; `phoneNumber is required`; `targetTariff is required`; `customerId is required`; `customerId must be a string`; `customerId must be C- followed by 4 digits` (steps 6 to 10); `phoneNumber must be 9 digits` (steps 11 to 13); `phoneNumber must be a string`; `targetTariff must be one of SMALL, MEDIUM, LARGE` (steps 15 to 17); `customerId is required` (step 18); `request body must be a JSON object` (steps 19 and 20). Steps 21 to 23 give the results stated in them.

### L04 — a second order for the same line is answered 409 DUPLICATE_ORDER

- **Goal:** an order for a line (customer and phone number) that already has an `ACCEPTED` order is refused with `409` `DUPLICATE_ORDER` whatever the tariff, nothing changes, another phone or another customer is not a duplicate, and an invalid request for the existing line is `400`, not `409`.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:**
  1. The first order: `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' | jq -r .orderId`
  2. The same order again: the same call with `-i`.
  3. The same line with another tariff: the same call with `"targetTariff": "SMALL"`, with `-w ' %{http_code}\n'`.
  4. The original order is unchanged: `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 | jq -c '[.orderId,.targetTariff,.status]'`
  5. Still one order: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq length`
  6. Another phone of the same customer: the same call with `"phoneNumber": "999000002"`, with `-o /dev/null -w ' %{http_code}\n'`.
  7. Another customer with the same phone: the same call with `"customerId": "C-1002"`, with `-o /dev/null -w ' %{http_code}\n'`.
  8. Validation before the duplicate rule: `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }'`
  9. The customer now has two orders: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq length`
- **Expected result:** step 1 `ORD-0001`; step 2 `409`, header `Content-Type: application/problem+json`, body `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"}`; step 3 the same body with ` 409`; step 4 `["ORD-0001","LARGE","ACCEPTED"]`; step 5 `1`; step 6 `201`; step 7 `201`; step 8 `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff must be one of SMALL, MEDIUM, LARGE"} 400`; step 9 `2`.

### L05 — an order read by its id has the same body that the creation returned

- **Goal:** the order read by its id is the same body that the creation returned, `createdAt` included, and reading does not change the state.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:**
  1. Create and keep the body: `curl -sS -w '%{http_code}\n' -o created.json -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'`
  2. Read it by id: `curl -sS -w '%{http_code}\n' -o fetched.json http://localhost:8080/api/v1/orders/ORD-0001`
  3. Compare the two bodies: `cmp created.json fetched.json && echo same`
  4. The identifying fields: `jq -c '[.orderId,.customerId,.phoneNumber,.targetTariff,.status]' fetched.json`
  5. Reading changes nothing: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq length`
- **Expected result:** step 1 `201`, and the file `created.json` holds the order `ORD-0001`; step 2 `200`; step 3 `same`; step 4 `["ORD-0001","C-1001","999000001","LARGE","ACCEPTED"]`; step 5 `1`. Cleanup: remove the files `created.json` and `fetched.json`.

### L06 — an unknown or malformed order id is answered 404 ORDER_NOT_FOUND

- **Goal:** an id that no order has, on an empty store, next to an existing order, or malformed, is answered `404` `ORDER_NOT_FOUND` as `application/problem+json`, and nothing else is returned.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:**
  1. An id on an empty store: `curl -sS -i http://localhost:8080/api/v1/orders/ORD-0001`
  2. Create the first order: `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' | jq -r .orderId`
  3. Another id next to an existing order: `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders/ORD-0002`
  4. A malformed id: `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders/abc`
  5. Negative control: `curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:8080/api/v1/orders/ORD-0001`
- **Expected result:** step 1 `404`, header `Content-Type: application/problem+json`, body `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0001 not found"}`; step 2 `ORD-0001`; step 3 `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0002 not found"} 404`; step 4 `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order abc not found"} 404`; step 5 `200`.

### L07 — the list of a customer holds only that customer's orders, newest first

- **Goal:** the list of a customer holds exactly that customer's orders in the reverse order of creation; a customer without orders gets `[]`; a missing or malformed customerId is answered `400` `VALIDATION_FAILED`.
- **Prerequisite:** `R01` runs, with an empty store.
- **Steps:**
  1. Order for `C-1001` and `999000001`: `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' | jq -r .orderId`
  2. Order for `C-1002` and `999000005`: the same call with `"customerId": "C-1002", "phoneNumber": "999000005", "targetTariff": "SMALL"`.
  3. Order for `C-1001` and `999000004`: the same call with `"phoneNumber": "999000004", "targetTariff": "SMALL"`.
  4. Order for `C-1001` and `999000002`: the same call with `"phoneNumber": "999000002", "targetTariff": "MEDIUM"`.
  5. The list of `C-1001`, newest first: `curl -sS -w '\n%{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=C-1001' | tail -n 1; curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq -r '.[].orderId'`
  6. Negative control, only the customer's own orders: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq '[.[].customerId] | unique'`
  7. The list of `C-1002`: `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1002' | jq -r '.[].orderId'`
  8. A customer without orders: `curl -sS -w ' %{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=C-3333'`
  9. No customerId: `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders`
  10. Wrong format of customerId: `curl -sS -w ' %{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=1001'`
  11. The three `C-1001` orders carry the same newest-first sequence, also when their `createdAt` values are equal (best effort by hand; the automated tests prove it with a fixed clock): `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' | jq -r '[.[].createdAt] | length'`
- **Expected result:** steps 1 to 4 give `ORD-0001`, `ORD-0002`, `ORD-0003`, `ORD-0004`; step 5 gives `200` and then the three lines `ORD-0004`, `ORD-0003`, `ORD-0001`; step 6 `["C-1001"]`; step 7 one line `ORD-0002`; step 8 `[] 200`; step 9 `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId is required"} 400`; step 10 `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400`; step 11 `3`.

## 3. Integration / E2E tests required in every round

**Mandatory report (TR3):** `target/surefire-reports/*.xml` — source: `conventions.md → ## Test reporting`

| ID | What it verifies | Recipe | Prerequisite | Last run |
|---|---|---|---|---|
| I01 | the started service answers the health check with the body OK on port 8080 | R01 | `R01` runs (the service is started and port 8080 is free) | cycle-01 |

### I01 — the started service answers the health check with the body OK on port 8080

- **Goal:** the started service is reachable on port 8080 and its health endpoint answers `OK`.
- **Prerequisite:** `R01` runs (the service is started by the startup command of R01).
- **Steps:**
  1. `curl -fsS http://localhost:8080/health`
- **Expected result:** the command prints `OK` and exits with code `0`.

## Non-promoted candidates (decision log)

- The restart with M2 and M3 set to an address where nothing listens, followed by the same create call, which must still answer 201 with no outgoing attempt — decision: `not to promote` (the stand-in of TMP-01; cycle 02 changes this answer by design) · cycle-01
