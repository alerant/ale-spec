# Cycle 01: core — Spec questions

_As an answer the number and the letter are enough; `ok` = the proposal, `all ok` = the proposal for every open question._

- [x] Q01 — Where are the orders stored? — Why it matters: it decides what survives a restart. → a map in memory (LLD section 6)
  - (a) a map in memory
  - (b) a database
  - proposal: (a), because the HLD allows no persistence
- [x] Q02 — What is the format of the order id? — Why it matters: it is part of the API contract and of the first acceptance criterion. → `ORD-` + a 4-digit counter (LLD section 6)
  - (a) `ORD-` + a 4-digit counter
  - (b) a random identifier
  - proposal: (a), because AC1 names `ORD-0001`, `ORD-0002`, …
- [x] Q03 — Does M1 check that the target tariff exists? — Why it matters: it decides which service answers an unknown tariff. → only the format; M2 decides (LLD section 6)
  - (a) only the format
  - (b) against a list of tariffs in M1
  - proposal: (a), because M2 owns the decision
- [x] Q04 — Are simultaneous identical requests, paging and retries handled? — Why it matters: it bounds the scope and the risk. → not handled (LLD section 6)
  - (a) not handled
  - (b) handled
  - proposal: (a), because the LLD defers them
- [x] Q05 — Is the stand-in behavior of this cycle (every valid order `ACCEPTED` without a price, M2 not called) a temporary structure? — Why it matters: a temporary layer needs a removal criterion, or it becomes permanent. → yes, recorded as TMP-01, removed in cycle 02
  - (a) yes, record it as temporary
  - (b) no
  - proposal: (a), because the roadmap marks it temporary
