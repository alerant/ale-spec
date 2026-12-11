# Cycle 01: core — Doc-sync plan

**Bootstrap:** from the code (route a) — chosen by the run's answers.
**Produced by:** the `as-doc-sync-planner` subagent (codebase mode). The finished replacement texts were applied directly into the target files (the target file is the persistent form of the text); questions are in `doc-sync-questions.md` (all closed with the proposal).

- [x] docs-generated/README.md — new — folder index (DS21, LD8a) (scope: folder index)
- [x] docs-generated/system-overview.md — new — as-built overview: summary, flows with diagrams, state model, endpoint inventory (scope: whole system behavior)
- [x] docs-generated/architecture.md — new — layers, build, tests, run, configuration, technical contracts verbatim (DS23), environment coordinates verbatim (DS25) (scope: build, run, configuration, contracts)
- [x] docs-generated/CHANGELOG.md — new — the cycle-01 entry (DS15) (scope: change log)
- [x] docs-generated/design-drift.md — new — TMP-01 and the no-WireMock deviation active; closed: none (DS20) (scope: design vs as-built)
- [x] docs-generated/test-inventory/unit/TI-U-0001.md — new — OrderRulesTest (scope: unit tests)
- [x] docs-generated/test-inventory/unit/TI-U-0002.md — new — OrderServiceTest (scope: unit tests)
- [x] docs-generated/test-inventory/integration/TI-I-0001.md — new — OrderApiTest (scope: integration tests)
- [x] docs-generated/test-inventory/integration/TI-I-0002.md — new — OrderWithoutPeersTest (scope: integration tests)
- [x] docs-generated/test-inventory/integration/TI-I-0003.md — new — ServiceStartupTest (scope: integration tests)
- [x] README.md (repo root, component README) — reconciliation — the result-line sentence corrected (scope: component README)
- [x] specs/test-conventions.md — new (TC6) — promoted Q02 rows 0–8 (block 0, recipe R01, L01–L07, I01), row 9 into the decision log (scope: recurring test expectations)
- [x] conventions.md — no action — owned by phase 00; the HLD reference (Q06) and the `Test structure` tree showing `test/` while the project uses `src/test/java` go into the closing message
- [x] docs/test-LLD.md — no action — read-only design input
- [x] specs/roadmap.md — no action — the cycle-01 entry and TMP-01 match the as-built system
- [x] Gates — `ds22-gate-check.py` PASS, `test-inventory-check.py --write-index` PASS, `tc8-gate-check.py` PASS (3 WARN: `application/problem+json` and the scratch files `created.json`/`fetched.json` are not repo paths — accepted); `doc_sync_scan` and `after_doc_sync` anchors: no bound instance
