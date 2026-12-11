# Cycle 01: core — Tasks

**Status:** `Done`

## Prerequisite documents

_The implementing agent reads these before execution._

- `specs/cycle-01-core/plan.md`

> `[RED]` = writing a test (it will fail) · `[GREEN]` = implementation (turning the test green) · `[CHECK]` = running a verification · `[OPS]` = non-TDD step (build, deploy, manual configuration, approval, rollback)

## Build and fixed clock — plan [P-BUILD], [P-TEST-SUITE]

> [!IMPORTANT]
> Machine prerequisites of the whole cycle: Java 21 and Maven 3.9 on the `PATH`, access to Maven Central for the first build, and port `8080` free for the integration category (`ServiceStartupTest`) and for the manual scenarios. The Java sources are formatted with `mvn -q spotless:apply` before every build check, because `spotless:check` runs in the `verify` phase and covers `src/test/java` too. Every test class carries `@Tag("unit")` or `@Tag("integration")`, because the project commands select the tests with `-Dgroups`.

No parallel tasks: `FixedClockConfig` compiles only with the `pom.xml` of T001.

- [x] T001 [GREEN] Create the Maven build (Spring Boot parent, Spotless, `build-info`, versions plugin) — `pom.xml` — plan [P-BUILD] (pom)
- [x] T002 [GREEN] Create the fixed-clock test configuration — `src/test/java/org/example/tariffchange/order/support/FixedClockConfig.java` — plan [P-TEST-SUITE] (fixed clock)
- [x] T003 [GREEN] Format the Java sources: `mvn -q spotless:apply` — plan [P-BUILD] (formatting)
- [x] T004 [CHECK] Run: `mvn -q spotless:check` — plan [P-BUILD] (formatting)

## Domain and store with the unit tests — plan [P-DOMAIN], [P-STORE], [P-TEST-UNIT]

- [x] T005 [GREEN] Create the `OrderStatus` enum and the `Order` record — `src/main/java/org/example/tariffchange/order/domain/OrderStatus.java`, `src/main/java/org/example/tariffchange/order/domain/Order.java` — plan [P-DOMAIN] (value types) ⟂ T006 ⟂ T007
- [x] T006 [GREEN] Create `ValidationException` and `DuplicateOrderException` — `src/main/java/org/example/tariffchange/order/domain/ValidationException.java`, `src/main/java/org/example/tariffchange/order/domain/DuplicateOrderException.java` — plan [P-DOMAIN] (exceptions) ⟂ T005 ⟂ T007
- [x] T007 [GREEN] Create `OrderNotFoundException` — `src/main/java/org/example/tariffchange/order/domain/OrderNotFoundException.java` — plan [P-DOMAIN] (exceptions) ⟂ T005 ⟂ T006
- [x] T008 [GREEN] Create the `StoredOrder` record and a compile-only `OrderStore` stub — `src/main/java/org/example/tariffchange/order/store/StoredOrder.java`, `src/main/java/org/example/tariffchange/order/store/OrderStore.java` — plan [P-STORE] (store stub) ⟂ T009
- [x] T009 [GREEN] Create a compile-only `OrderRules` stub — `src/main/java/org/example/tariffchange/order/domain/OrderRules.java` — plan [P-DOMAIN] (OrderRules stub) ⟂ T008
- [x] T010 [GREEN] Create a compile-only `OrderService` stub — `src/main/java/org/example/tariffchange/order/domain/OrderService.java` — plan [P-DOMAIN] (OrderService stub)
- [x] T011 [RED]   Write the `OrderRulesTest` unit tests — `src/test/java/org/example/tariffchange/order/domain/OrderRulesTest.java` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-01, TC-02, TC-03, TC-04, TC-05, TC-06] ⟂ T012
- [x] T012 [RED]   Write the `OrderServiceTest` unit tests — `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-07, TC-08, TC-09, TC-10, TC-11, TC-12, TC-13, TC-14, TC-15, TC-16] ⟂ T011
- [x] T013 [GREEN] Implement `OrderStore` in place of the stub — `src/main/java/org/example/tariffchange/order/store/OrderStore.java` — plan [P-STORE] (store logic) ⟂ T014
- [x] T014 [GREEN] Implement `OrderRules` in place of the stub — `src/main/java/org/example/tariffchange/order/domain/OrderRules.java` — plan [P-DOMAIN] (OrderRules) ⟂ T013
- [x] T015 [GREEN] Implement `OrderService` in place of the stub — `src/main/java/org/example/tariffchange/order/domain/OrderService.java` — plan [P-DOMAIN] (OrderService)
- [x] T016 [GREEN] Format the Java sources: `mvn -q spotless:apply` — plan [P-BUILD] (formatting)
- [x] T017 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_customerIdRefused -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-01]
- [x] T018 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_customerIdAccepted -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-02]
- [x] T019 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_phoneNumberRefused -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-03]
- [x] T020 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_phoneNumberAccepted -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-04]
- [x] T021 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_targetTariffRefused -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-05]
- [x] T022 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest#m1_1_02_targetTariffAccepted -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderRulesTest) — test [TC-06]
- [x] T023 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_01_validOrderSaved -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-07]
- [x] T024 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_01b_idsConsecutive -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-08]
- [x] T025 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_02_refusedSavesNothing -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-09]
- [x] T026 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_03_duplicateRefused -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-10]
- [x] T027 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_03_lineIsCustomerAndPhone -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-11]
- [x] T028 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_03_validationBeforeDuplicate -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-12]
- [x] T029 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_04_getReturnsOrder -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-13]
- [x] T030 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_05_unknownIdNotFound -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-14]
- [x] T031 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_06_listNewestFirst -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-15]
- [x] T032 [CHECK] Run: `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest#m1_1_06_listEmptyAndInvalid -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-UNIT] (OrderServiceTest) — test [TC-16]
- [x] T033 [CHECK] Run: `mvn -q spotless:check` — plan [P-BUILD] (formatting)

## API and bootstrap with the integration tests — plan [P-APP], [P-API], [P-TEST-INT]

> [!IMPORTANT]
> Port `8080` has to be free: `ServiceStartupTest` starts the real server on it (`webEnvironment = DEFINED_PORT`).

- [x] T034 [RED]   Write the `OrderApiTest` integration tests — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` — plan [P-TEST-INT] (OrderApiTest) — test [TC-17, TC-18, TC-19, TC-20, TC-21, TC-22, TC-23, TC-24] ⟂ T035 ⟂ T036
- [x] T035 [RED]   Write the `OrderWithoutPeersTest` integration test — `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java` — plan [P-TEST-INT] (OrderWithoutPeersTest) — test [TC-25] ⟂ T034 ⟂ T036
- [x] T036 [RED]   Write the `ServiceStartupTest` integration tests — `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java` — plan [P-TEST-INT] (ServiceStartupTest) — test [TC-26, TC-27] ⟂ T034 ⟂ T035
- [x] T037 [GREEN] Create the application class with the `Clock` bean — `src/main/java/org/example/tariffchange/order/OrderServiceApplication.java` — plan [P-APP] (application class) ⟂ T038 ⟂ T039 ⟂ T040
- [x] T038 [GREEN] Create the startup logger — `src/main/java/org/example/tariffchange/order/StartupLogger.java` — plan [P-APP] (startup line) ⟂ T037 ⟂ T039 ⟂ T040
- [x] T039 [GREEN] Create the application configuration — `src/main/resources/application.yml` — plan [P-APP] (configuration) ⟂ T037 ⟂ T038 ⟂ T040
- [x] T040 [GREEN] Create the empty `client` layer — `src/main/java/org/example/tariffchange/order/client/package-info.java` — plan [P-APP] (client layer) ⟂ T037 ⟂ T038 ⟂ T039
- [x] T041 [GREEN] Create the `OrderResponse` and `ProblemBody` records — `src/main/java/org/example/tariffchange/order/api/OrderResponse.java`, `src/main/java/org/example/tariffchange/order/api/ProblemBody.java` — plan [P-API] (JSON shapes)
- [x] T042 [GREEN] Create the exception handler — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java` — plan [P-API] (error answers) ⟂ T043 ⟂ T044
- [x] T043 [GREEN] Create the order endpoints — `src/main/java/org/example/tariffchange/order/api/OrderController.java` — plan [P-API] (order endpoints) ⟂ T042 ⟂ T044
- [x] T044 [GREEN] Create the health endpoint — `src/main/java/org/example/tariffchange/order/api/HealthController.java` — plan [P-API] (health endpoint) ⟂ T042 ⟂ T043
- [x] T045 [GREEN] Format the Java sources: `mvn -q spotless:apply` — plan [P-BUILD] (formatting)
- [x] T046 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_01_createReturns201 -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-17]
- [x] T047 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_01b_idsConsecutive -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-18]
- [x] T048 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_02_invalidInputsRefused -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-19]
- [x] T049 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_03_duplicateIs409 -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-20]
- [x] T050 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_04_getById -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-21]
- [x] T051 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_05_unknownIdIs404 -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-22]
- [x] T052 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_06_listNewestFirst -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-23]
- [x] T053 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#m1_1_06_listEmptyAndInvalid -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderApiTest) — test [TC-24]
- [x] T054 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderWithoutPeersTest#m1_1_01_noOutgoingCall -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (OrderWithoutPeersTest) — test [TC-25]
- [x] T055 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=ServiceStartupTest#m1_1_01_healthAndInfoOnPort8080 -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (ServiceStartupTest) — test [TC-26]
- [x] T056 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=ServiceStartupTest#m1_1_01_jsonLogsWithoutBanner -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-TEST-INT] (ServiceStartupTest) — test [TC-27]
- [x] T057 [CHECK] Run: `mvn -q -DskipTests package` — plan [P-BUILD] (jar packaging)

## README and gate configuration — plan [P-README], [P-CONVENTIONS]

No parallel tasks: the `conventions.md` rows are rewritten only after the commands of the groups above have run on the new build.

- [x] T058 [GREEN] Create the first README of the component — `README.md` — plan [P-README]
- [x] T059 [GREEN] Replace the three `planned` rows of `## Test execution` and `## Versioning` with the real commands and add the port row of `## Ports and services` — `conventions.md` — plan [P-CONVENTIONS]
- [x] T060 [CHECK] Run: `! grep -n 'planned — mvn' conventions.md` — plan [P-CONVENTIONS]

## Manual scenarios against the packaged jar — plan [P-API]

> [!IMPORTANT]
> Each scenario starts with an empty store, so the service is started before and stopped after every scenario. The start step builds the pid file `.service.pid` and the log `service.log` in the repository root; the stop step removes both. Port `8080` has to be free.

No parallel tasks: the scenarios share port `8080` and the pid file.

- [x] T061 [OPS]   Build the jar: `mvn -q -DskipTests package` — plan [P-API] (manual scenarios)
- [x] T062 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-01]
- [x] T063 [OPS]   Run all steps of `TS-01` (they include the restart with unreachable peers) — plan [P-API] (manual scenario TS-01) — test [TS-01]
- [x] T064 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-01]
- [x] T065 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-02]
- [x] T066 [OPS]   Run all steps of `TS-02` — plan [P-API] (manual scenario TS-02) — test [TS-02]
- [x] T067 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-02]
- [x] T068 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-03]
- [x] T069 [OPS]   Run all steps of `TS-03` — plan [P-API] (manual scenario TS-03) — test [TS-03]
- [x] T070 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-03]
- [x] T071 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-04]
- [x] T072 [OPS]   Run all steps of `TS-04` — plan [P-API] (manual scenario TS-04) — test [TS-04]
- [x] T073 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-04]
- [x] T074 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-05]
- [x] T075 [OPS]   Run all steps of `TS-05` — plan [P-API] (manual scenario TS-05) — test [TS-05]
- [x] T076 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-05]
- [x] T077 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-06]
- [x] T078 [OPS]   Run all steps of `TS-06` — plan [P-API] (manual scenario TS-06) — test [TS-06]
- [x] T079 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-06]
- [x] T080 [OPS]   Start the service and wait for it: `(java -jar target/order-service-0.1.0.jar >> service.log 2>&1 & echo $! >> .service.pid) && until curl -fsS http://localhost:8080/health; do sleep 1; done` — plan [P-API] (manual scenarios) — test [TS-07]
- [x] T081 [OPS]   Run all steps of `TS-07` — plan [P-API] (manual scenario TS-07) — test [TS-07]
- [x] T082 [OPS]   Stop the service and remove its files: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log; echo stopped` — plan [P-API] (manual scenarios) — test [TS-07]
- [x] T083 [CHECK] Run: `test ! -e .service.pid && test ! -e service.log` — plan [P-API] (manual scenarios)

## Plan coverage (reverse table)

_Every plan section bearing a `[P-…]` ID appears here, with the tasks belonging to it._

| Plan section (ID + title) | Tasks | Group |
|---|---|---|
| `[P-BUILD]` The Maven build, the formatting check and the version plumbing | T001, T003, T004, T016, T033, T045, T057 | 1, 2, 3 |
| `[P-APP]` The application bootstrap, the configuration and the startup line | T037, T038, T039, T040 | 3 |
| `[P-DOMAIN]` The order, the input rules and the order use cases | T005, T006, T007, T009, T010, T014, T015 | 2 |
| `[P-STORE]` The in-memory order store and the id counter | T008, T013 | 2 |
| `[P-API]` The REST endpoints, the JSON shapes and the error answers | T041, T042, T043, T044, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | 3, 5 |
| `[P-README]` The README of the new component | T058 | 4 |
| `[P-CONVENTIONS]` The gate configuration moves with the build | T059, T060 | 4 |
| `[P-TEST-SUITE]` The unit and integration test classes and the fixed clock | T002 | 1 |
| `[P-TEST-UNIT]` Unit tests | T011, T012, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032 | 2 |
| `[P-TEST-INT]` Integration tests | T034, T035, T036, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056 | 3 |

## Test coverage

_Every `TS-NN` scenario of the plan and every category of the run table appears here._

| Plan test (`TS-NN` / `TC-NN` / category) | Creating task | Running task | Note |
|---|---|---|---|
| `TC-01` customerId refused | T011 | T017 | unit |
| `TC-02` customerId accepted | T011 | T018 | unit |
| `TC-03` phoneNumber refused | T011 | T019 | unit |
| `TC-04` phoneNumber accepted | T011 | T020 | unit |
| `TC-05` targetTariff refused | T011 | T021 | unit |
| `TC-06` targetTariff accepted | T011 | T022 | unit |
| `TC-07` valid order saved | T012 | T023 | unit |
| `TC-08` consecutive ids | T012 | T024 | unit |
| `TC-09` refused request saves nothing | T012 | T025 | unit |
| `TC-10` duplicate refused | T012 | T026 | unit |
| `TC-11` the line is customer and phone | T012 | T027 | unit |
| `TC-12` validation before duplicate | T012 | T028 | unit |
| `TC-13` get returns the order | T012 | T029 | unit |
| `TC-14` unknown id not found | T012 | T030 | unit |
| `TC-15` list newest first | T012 | T031 | unit |
| `TC-16` empty and invalid list | T012 | T032 | unit |
| `TC-17` create answers 201 | T034 | T046 | integration |
| `TC-18` consecutive ids over HTTP | T034 | T047 | integration |
| `TC-19` invalid inputs answered 400 | T034 | T048 | integration |
| `TC-20` duplicate answered 409 | T034 | T049 | integration |
| `TC-21` get by id | T034 | T050 | integration |
| `TC-22` unknown id answered 404 | T034 | T051 | integration |
| `TC-23` list newest first over HTTP | T034 | T052 | integration |
| `TC-24` empty and invalid list over HTTP | T034 | T053 | integration |
| `TC-28` framework errors are problem answers | T084 | T086 | integration |
| `TC-25` no outgoing call | T035 | T054 | integration |
| `TC-26` port 8080, health and build version | T036 | T055 | integration |
| `TC-27` JSON log lines without banner | T036 | T056 | integration |
| `TS-01` valid order, no other service | — (the scenario text is in the plan) | T063 | manual `[OPS]` step against the packaged jar |
| `TS-02` consecutive ids | — (the scenario text is in the plan) | T066 | manual `[OPS]` step |
| `TS-03` refused fields, nothing saved | — (the scenario text is in the plan) | T069 | manual `[OPS]` step |
| `TS-04` duplicate refused | — (the scenario text is in the plan) | T072 | manual `[OPS]` step |
| `TS-05` get by id | — (the scenario text is in the plan) | T075 | manual `[OPS]` step |
| `TS-06` unknown or malformed id | — (the scenario text is in the plan) | T078 | manual `[OPS]` step |
| `TS-07` list of the customer, newest first | — (the scenario text is in the plan) | T081 | manual `[OPS]` step |
| unit (run table) | T011, T012 | — (`validate` phase: 07 runs `mvn -q test -Dgroups=unit` from the table) | unit |
| integration (run table) | T034, T035, T036 | — (`validate` phase: 07 runs `mvn -q verify -Dgroups=integration` from the table) | integration |

## drift-01 — plan [P-API], [P-README], [P-TEST-INT]

_Framework errors use the problem format with generic codes (`FT-10`). The code of the `ApiExceptionHandler` catch-all and the `TC-28` test body already exist from the round 1 fix; these tasks close the open review items of round 2._

- [x] T084 [GREEN] Extend the test `frameworkErrorsUseProblemFormat` with the unexpected-failure case: a controller call that throws a `RuntimeException` is answered `500` `application/problem+json`, `$.code` `INTERNAL_ERROR`, `$.detail` `Unexpected error` — `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` — plan [P-TEST-INT] (TC-28) — test [TC-28]
- [x] T085 [GREEN] In the catch-all handler return the standard reason phrase of the status as `detail` for a framework `ErrorResponse` (never the raw parser text), and resolve the `HttpStatus` once into a local variable — `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java` — plan [P-API] (ApiExceptionHandler) — test [TC-28]
- [x] T086 [CHECK] Run: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest#frameworkErrorsUseProblemFormat -Dsurefire.failIfNoSpecifiedTests=false` — plan [P-API] (ApiExceptionHandler) — test [TC-28]

## Changes

| drift | reason category | what changed | approved by | date | drift file |
|---|---|---|---|---|---|
| drift-01 | missed | the `## drift-01` section: T084–T086 (the 500 test, the framework `detail`, the `TC-28` check) and a Test coverage row for TC-28 | non-interactive validation run (approved in advance) | 2026-12-10 | `plan-drift-01.md` |
