> **Covered:** up to cycle-01 · **Last updated:** cycle-01 (2026-12-10) · **Generator/scope:** the detailed change log of the behavior and of the documents of order-service, one entry per closed cycle (DS15).

# order-service — Changelog

## cycle-01 — core (2026-12-10)

**What changed in the behavior:** the service is new. It saves a tariff change order (`POST /api/v1/orders`: `201`, `400`, `409`), returns it by id (`GET /api/v1/orders/{orderId}`: `200`, `404`), and lists a customer's orders newest first (`GET /api/v1/orders?customerId=`: `200`, `400`). The input is checked (M1-R1), and a second order for the same line is refused (M1-R2). M2 and M3 are not called: every valid order is saved as `ACCEPTED` without a price (TMP-01). Operations: `GET /health`, `GET /actuator/info`, the startup line and JSON log lines.

**What changed in the documents:** the bootstrap of docs-generated/ from the code (route a): README.md (the folder index), system-overview.md, architecture.md, CHANGELOG.md, design-drift.md and test-inventory/ (unit and integration, five items). The root README.md, the component README, was checked; its sentence about the result lines was corrected. specs/test-conventions.md records the recurring test expectations as decided at the promotion question of the doc-sync.

**Renames:** none.

**Temporary structures:** TMP-01 (compatibility version) is recorded in specs/roadmap.md; its removal is planned for cycle-02 (connect-m2).

**Deleted from the documents:** none.
