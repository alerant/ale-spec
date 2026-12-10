> **Covered:** up to cycle-01 · **Last updated:** cycle-01 (2026-12-10) · **Generator/scope:** the deviations between the design (docs/test-LLD.md and the deviations named in the spec of each cycle) and the as-built order-service; the HLD is not in the repository, so it is not compared.

# order-service — Design drift

## Active deviations

- **TMP-01 — no call to M2 or M3; every valid order is saved as ACCEPTED without a price** — Design: docs/test-LLD.md §3 (M2 is called for every order, M3 when configured), §4 (M1-R3 to M1-R6), §5 cycle 2, and §9 (the startup line `pricing=<on|off>`). As-built: cycle 01 calls neither M2 nor M3; `ELIGIBILITY_SERVICE_URL`, `PRICING_SERVICE_URL` and their timeouts are not read; every valid order is `ACCEPTED` with `price` `null`; the startup line always says `pricing=off`. Justification/status: a temporary structure named in the spec (TMP-01, compatibility version); the removal criterion and the removing cycle are in specs/roadmap.md (Removal items, cycle-02 connect-m2). Open until cycle-02 is closed.
- **Integration tests without WireMock** — Design: docs/test-LLD.md §7 (integration: the API with M2 and M3 replaced by an in-process WireMock). As-built: cycle 01 has no WireMock; the test that proves that no outgoing call happens uses a JDK `com.sun.net.httpserver.HttpServer` with a request counter (plan-questions of cycle-01, Q03 item 4, approved). Justification/status: there is no outgoing call to mock in cycle 01; WireMock comes with cycle 02 (roadmap, mock strategy). Open until cycle-02 is closed.

## Closed deviations

- none yet.

## Notes (checked, not deviations)

- The spec decisions FT-02, FT-05, FT-06 and FT-10 settle cases that docs/test-LLD.md does not describe: the list query without a valid customerId, the malformed order id, a body that is not a JSON object, and the framework errors. The LLD is silent on them, so they are extensions, not deviations.
- The endpoints `GET /health`, `GET /actuator/info` and `GET /actuator/health` are not in docs/test-LLD.md section 2. They are recorded as as-built extensions in system-overview.md, not as drift (doc-sync question Q07, decided).
- The HLD (Confluence) was not available to the doc-sync. The comparison uses the LLD mirror in docs/ and the spec only; declaring the HLD in `conventions.md` is a `/as-project-setup references` request.
