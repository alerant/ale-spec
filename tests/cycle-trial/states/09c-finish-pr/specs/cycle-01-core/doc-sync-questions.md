# Cycle 01: core — Doc-sync questions

_Non-interactive test run: every question was closed with the proposal of the planner (`all ok`), as instructed by the run's answers ("approve every step")._

- [x] Q01 — Do you confirm this bootstrap plan of `docs-generated/` (route a, mode codebase), so that the main agent may apply its items? — Why it matters: the bootstrap is a one-off large piece of work, and the skill starts it only after a confirmation. → (a) yes, apply all items in the order of the plan
  - (a) yes, apply all items in the order of the plan
  - (b) yes, but sliced: first system-overview.md and architecture.md, then the rest, with a gate run after each slice
  - (c) no, hold the bootstrap
  - proposal: (a), because every item is a new file with a finished text, and the gates check the result afterwards.
- [x] Q02 — Which tests and environment coordinates of cycle-01 should go into `specs/test-conventions.md` (TC12)? — Why it matters: it decides whether the file is created and what it holds. → (a) all suggested: rows 0 to 8 go in, row 9 goes to the decision log

| # | Behavior (as it would be written) | Section | Recipe | Suggestion | Justification |
|---|---|---|---|---|---|
| 0 | block 0: the local URL `http://localhost:8080`, port 8080, the health endpoint, the debug port 5005, no test user | 0 | — | to promote | the values are the non-secret KO1 coordinates of the cycle, verified by the runs T062 to T081 |
| 1 | TS-01: a valid order is created as `ACCEPTED` with `ORD-0001` and needs no other service | 2 | R01 | to promote | the create path is the baseline of every later cycle |
| 2 | TS-02: ids follow the order of saving; a refused request uses no id | 2 | R01 | to promote | the id rule is the regression base of the next cycles |
| 3 | TS-03: the 20 invalid inputs are answered 400 VALIDATION_FAILED and nothing is saved | 2 | R01 | to promote | the input rules are the contract the later cycles keep |
| 4 | TS-04: a duplicate line is answered 409; another phone or customer is accepted; validation comes first | 2 | R01 | to promote | the duplicate rule R-3 stays in every cycle |
| 5 | TS-05: an order read by its id is the same body as the creation | 2 | R01 | to promote | the get contract is stable |
| 6 | TS-06: an unknown or malformed id is answered 404 ORDER_NOT_FOUND | 2 | R01 | to promote | the not-found contract is stable |
| 7 | TS-07: the list is per customer, newest first; an empty or invalid query is handled as specified | 2 | R01 | to promote | the list contract is stable |
| 8 | the started service answers the health check with OK on port 8080 | 3 | R01 | to promote | the readiness check of the recipe itself |
| 9 | the restart with M2 and M3 unreachable, then the same create, with no outgoing attempt | 2 | R01 | stays cycle-local | the stand-in of TMP-01; cycle 02 changes the answer by design |

  - (a) all suggested (rows 0 to 8 go in, row 9 goes to the decision log)
  - (b) the numbers you name
  - (c) none
  - proposal: (a), because every row is verified and reproducible from the recipe R01.
- [x] Q03 — Should the seven manual scenarios TS-01 to TS-07 become a manual test category (`manual`, prefix `M`) in the inventory? — Why it matters: LD11 lets a manual item enter the inventory only through a manual test plan, and this cycle has none. → (a) no manual category now
  - (a) no manual category now; the scenarios stay in plan.md as cycle-local acceptance checks, and the automated tests plus the promoted recipe cover the same behavior
  - (b) add the manual category now, with the recurring scenarios as TI-M items
  - (c) wait until a manual-test-plan.md exists and decide then
  - proposal: (a), because the scenarios repeat the automated cases by hand and do not repeat on their own.
- [x] Q04 — Should the inventory have one item per test class (five items) or one item per test method (28 items)? — Why it matters: it sets the number and the size of the item files; the discovery and the Surefire selector both work on the class. → (a) one item per class
  - (a) one item per class (the five files of the glob)
  - (b) one item per test method, with the method name as the selector
  - proposal: (a), because the discovery is per file and `-Dtest=<Class>` is the selector that the run commands use.
- [x] Q05 — Should the unit and integration categories keep the same glob, with the `@Tag` deciding the folder? — Why it matters: `### Test file locations` gives both categories `src/test/java/**/*Test.java`, so each category discovers all five files; only the tag separates them. → (a) keep the globs; the folder follows the tag
  - (a) keep the globs; the folder follows the tag: OrderRulesTest and OrderServiceTest in unit, the other three in integration
  - (b) narrow the globs by path through `/as-project-setup test-execution`
  - proposal: (a), because the current folder split is already correct, and narrowing the globs would only change the discovery, not the items.
- [x] Q06 — Should the HLD be declared in `conventions.md`, section `## Project references`? — Why it matters: the spec cites HLD sections, but the section says HLD `—`, so the drift comparison has no HLD level. → (a) yes, declare it — NOT done by the doc-sync (conventions.md belongs to phase 00); the command is in the closing message
  - (a) yes: declare the Confluence HLD as a reference through `/as-project-setup references`
  - (b) no: the drift comparison covers the LLD mirror and the spec only
  - proposal: (a), because the engineering rules and the error format of the spec come from that HLD.
- [x] Q07 — Should the operational endpoints `GET /health`, `GET /actuator/info`, `GET /actuator/health` and the `pricing=off` startup line be recorded as as-built extensions or as design drift? — Why it matters: docs/test-LLD.md names none of them. → (a) as-built extensions, no drift entry
  - (a) as-built extensions in system-overview.md, with no drift entry
  - (b) an active entry in design-drift.md
  - proposal: (a), because the plan ties them to the engineering rules of the HLD, so they are not a deviation.
- [x] Q08 — Should `implement` be added to `Report phases` in `conventions.md`, section `## Test reporting`? — Why it matters: `test-report/implement/` holds Surefire XML from the implementation run, which no gate requires. → (a) keep `validate`; `conventions.md` is not touched
  - (a) keep `validate`; the implementation XML stays as working evidence
  - (b) add `implement`, so that the reports of the implementation run are generated and gated (TR6)
  - proposal: (a), because the validation rounds are the evidence that the cycle is closed.
