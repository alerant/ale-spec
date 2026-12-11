Answers:
- Create the three cycles of LLD section 5, in this order: `core` (cycle 1 — save, get and list orders; M1-R1, M1-R2; M2 not called yet), `connect-m2` (cycle 2 — M1-R3 to M1-R7 against the mocks, the first real integration on devint), `cancel` (cycle 3 — `POST /api/v1/orders/{orderId}/cancel`). The cycle design input of each is `docs/test-LLD.md`, its own section.
- Dependencies: `connect-m2` after `core`; `cancel` after `core`.
- The reason codes ("Later") are not a cycle.
- Work in this checkout — do not create a parallel worktree.
