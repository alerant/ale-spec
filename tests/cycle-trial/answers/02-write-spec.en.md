Answers (cycle 1, `core`):
- The acceptance criteria are those of LLD section 5, cycle 1: AC1 a valid order returns `201` with status `ACCEPTED` and id `ORD-0001`, `ORD-0002`, …; AC2 a missing or wrong field returns `400` `VALIDATION_FAILED`; AC3 a second order for the same line returns `409` `DUPLICATE_ORDER`; AC4 get by id returns the order, an unknown id → `404`; AC5 the list returns only that customer's orders, newest first.
- Open questions get the defaults of LLD section 6: storage a map in memory; the id `ORD-` + a 4-digit counter; M1 checks only the tariff's format; simultaneous identical requests, paging and retries are not handled.
- Temporary structure: in this cycle every valid order is `ACCEPTED` without a price, M2 is not called — record it as temporary, removed in cycle 2.
- Approve the spec as written.
