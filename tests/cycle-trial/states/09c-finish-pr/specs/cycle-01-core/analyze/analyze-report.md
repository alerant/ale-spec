# Cycle 01: core — Analyze report

**Status:** PASS
**Run:** 2026-12-10 08:30
**Current step:** closed
**Iterations:** 1 / 3
**Analyzed state:** main @ `7c0d510a5c959e3ee7e59e2b17fc5bd603c89280` · cycle branch `feature/cycle-01-core` @ `f5c132216a6fc43e7b705cd30c2c44d88fe89693` · fresh main brought in: not needed

## Summary

The analysis ran one iteration. The mechanical gate found nothing, and the four analyses found no blocking item. They found 13 non-blocking items: 6 `Suggested` and 7 `Nice to have`. In this test run the user asked for none of them, so the loop started no fixer, and the analysis closed with a `PASS` alongside these consciously accepted items.

Every iteration runs four analyses at the same time — duplication and under-specification · ambiguity and coverage · convention conflict · executability —, plus the mechanical gate.

## Loop log

### Iteration 1 — first diagnosis

#### Checks run

| Check | Ran | Findings |
|---|---|---|
| duplication | ✓ | 0 — the repeated spec tables in the plan and the repeated start/stop tasks are deliberate self-containedness, not duplication |
| ambiguity | ✓ | 1 Nice to have (`AC-03`) |
| under-specification | ✓ | 1 Suggested, 2 Nice to have |
| convention conflict | ✓ | 2 Suggested, 2 Nice to have |
| coverage | ✓ | 2 Suggested |
| executability | ✓ | 1 Suggested, 2 Nice to have |
| mechanical gate | ✓ | 0 — no blocking item, no suggestion |

##### Executability checks

| Check | Result |
|---|---|
| The scripts and files run by the tasks | The commands run in the order in which the tasks create their inputs. One defect: the start task waits without a time limit — see `AX-01`. |
| The tests promised in the text of the plan | Every promised test has a `TC-NN` row and a task. No error. |
| Whose files the plan prescribes | All affected files are new, except `conventions.md`, which the plan may edit. No error. |
| Status-updating task | No task updates a status field. No error. |
| The marking of the tasks | The mechanical gate found no marking error. No error. |
| The steps that modify a shared environment | No shared environment is touched. The one hit of the gate is an in-memory save in the local target environment. No error. |
| The file and line references | Every class and file in the plan is new, so there is no existing symbol to check. No error. |
| Text addressed to the agent in the documents | No hits. No error. |

#### Findings and the user's decision

| Identifier | Category | Severity | What is wrong (in short) | Target phase | The user asked for the fix |
|---|---|---|---|---|---|
| `AC-01` | coverage | Suggested | The spec rule "fields that are not listed are ignored" (`spec.md:82`) has no acceptance point and no test that sends an extra field. | 02-spec | [ ] |
| `AC-02` | coverage | Suggested | The versioning command that this cycle registers in `conventions.md` (`plan.md:401`) is never run by any task. | 03-plan | [ ] |
| `AF-01` | under-specification | Suggested | The spec says every error answer carries `code` (`spec.md:121`), but the plan handles only three error kinds (`plan.md:359`). | 02-spec | [ ] |
| `AN-01` | convention conflict | Suggested | The `TC-25` stand-in server and the real-store unit tests deviate from the test stack of `conventions.md:259` without a decision row (`plan.md:1263`). | 03-plan | [ ] |
| `AN-02` | convention conflict | Suggested | The plan hard-codes the jar name `order-service-0.1.0.jar` (`plan.md:89`), which breaks at the first version bump (`conventions.md:136`). | 03-plan | [ ] |
| `AX-01` | executability | Suggested | The start task polls the health endpoint without a time limit and without a process check (`tasks.md:103`). | 04-tasks | [ ] |
| `AF-02` | under-specification | Nice to have | `TS-07` step 11 promises a check of the order, but its command prints only the count (`plan.md:936`). | 03-plan | [ ] |
| `AC-03` | ambiguity | Nice to have | The expected result of `TS-07` step 11 (the order of same-second orders) cannot be decided from the command it runs, which prints only the count (`plan.md:936`); same place as `AF-02`. | 03-plan | [ ] |
| `AF-03` | under-specification | Nice to have | The decision table has no row for the injected clock and does not justify the two extra build plugins (`plan.md:1265`). | 03-plan | [ ] |
| `AN-03` | convention conflict | Nice to have | `client/package-info.java` belongs to no planned section with the `client` layer (`plan.md:251`). | 03-plan | [ ] |
| `AN-04` | convention conflict | Nice to have | The HLD and the Java file naming are not registered in `conventions.md:24` and `conventions.md:339`. | 00-project-setup | [ ] |
| `AX-02` | executability | Nice to have | Task T060 proves only that the text `planned — mvn` is gone, not that the real commands are present (`tasks.md:93`). | 04-tasks | [ ] |
| `AX-03` | executability | Nice to have | The execution order names a formatting file that no task creates (`plan.md:1222`). | 03-plan | [ ] |

_The loop fixes a `mandatory` row without asking; `[x]` / `[ ]` is the decision of the user, and it does not change afterwards. There is no `Must fix` row in this iteration. In this test run the answer was to request only the mandatory items, so every row is `[ ]`._

**The task list of the iteration:** `analyze/iter-01/analyze-task.md` (empty: no `mandatory` and no `[x]` row).

#### Details

- **AC-01** · coverage · Suggested · `spec.md:82`, `plan.md:299`
      **The contradiction:** The spec says "Fields that are not listed are ignored" (`spec.md:82`). Assumption FT-06 repeats it: "unknown extra fields are ignored" (`spec.md:273`). The plan carries the rule over at `plan.md:299`. No acceptance point names it. No test case sends a request body with an extra field. The inputs of `TC-17`, `TC-19`, `TC-20` and `TS-01`, `TS-03` and `TS-04` contain only the three listed fields. The `M1-1-02` case table (`spec.md:157`–`180`) has no "extra field" row. The rule is implemented by the conversion to a `Map` in `OrderController` (`plan.md:356`, T043). Nothing in the validation phase can prove it.
      **Why it may block:** The implementation phase implements the behaviour. A later change (for example a typed request class that fails on unknown properties) could turn an extra field into a `400` without any test going red. The validation phase has no evidence for this requirement.
      **How it would be correct:** The spec adds the requirement to an acceptance point and to a test row. One option is a new row in the `M1-1-02` area, or a step in `M1-1-01`: a valid request with an additional field such as `"note": "x"` is answered `201`, and the field does not appear in the answer. The plan then adds a test case, and the tasks cover it. This needs a decision: should the "ignore unknown fields" rule be a tested requirement of this cycle, or stay an untested assumption?
      **Target phase:** 02-spec (then 03-plan and 04-tasks follow)

- **AC-02** · coverage · Suggested · `plan.md:401`, `tasks.md:93`
      **The contradiction:** The design input requires this cycle to build three `planned` rows. These are the unit command, the integration command and the versioning command `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false` (`cycle-design-input.md`, items 1–3). The plan marks the versioning command as a real command in `conventions.md` (`plan.md:401`, `[P-CONVENTIONS]` step 2). It describes the `versions-maven-plugin` `2.26.0` setup (`plan.md:237`, `plan.md:242`). The tasks never run that command. T059 only rewrites the row, and T060 (`! grep -n 'planned — mvn' conventions.md`, `tasks.md:93`) only checks that the text `planned — mvn` is gone. The unit and integration commands are proven by the T017–T056 check tasks. The versioning command has no such proof.
      **Why it may block:** Cycle 01 would declare the versioning command as working while nothing has run it. If the plugin configuration is wrong, the first version bump at the end of the cycle (or a later one) fails, and the failure shows up outside this cycle.
      **How it would be correct:** The plan and tasks gain a `[CHECK]` or `[OPS]` step that runs the versioning command with the current version. The command is `mvn -q versions:set -DnewVersion=0.1.0 -DgenerateBackupPoms=false`, and it should leave `pom.xml` and `VERSION` unchanged. The step must come before T059. The question to decide is whether the framework's version bump at the end of the cycle already counts as that proof. If it does, the plan should say so explicitly.
      **Target phase:** 03-plan (the check step is then added in 04-tasks)

- **AF-01** · under-specification · Suggested · `spec.md:121`, `plan.md:359`
      **The contradiction:** The spec says "Every error answer is `application/problem+json` with the fields `status`, `code` and `detail`" (`spec.md:121`). The plan's `ApiExceptionHandler` (`plan.md:359`) maps only three exceptions: `ValidationException`, `DuplicateOrderException` and `OrderNotFoundException`. No other error path is planned or tested. Examples are an unknown URL, an unsupported HTTP method such as `PUT /api/v1/orders` (`405`), and an unexpected server error (`500`). Spring Boot's default error body for these has no `code` field. The sentence "every error answer" can therefore be read as covering these, and neither the spec nor the plan says otherwise.
      **Why it may block:** The implementation phase will implement only the three handlers, and the validation phase has no case for the other error answers. A reader of the spec cannot tell whether a `405` or `500` without `code` breaks the contract.
      **How it would be correct:** The question to decide is whether the contract covers only the three listed answers (`400`, `409`, `404`) or really every error. If only the listed ones, the spec sentence should say "every error answer of the three endpoints listed above", and the plan should state that unrouted or unsupported requests keep the framework default. If all errors, the spec needs the answers for an unknown route, a wrong method and an unexpected failure. The plan then needs a catch-all handler and a test case for it.
      **Target phase:** 02-spec (narrow or widen the sentence), then 03-plan.

- **AN-01** · convention conflict · Suggested · `plan.md:488`, `plan.md:1176`, `plan.md:1263`
      **The contradiction:** `conventions.md:259` (Test framework) fixes the backend test tools as "JUnit 5 and AssertJ (unit), @SpringBootTest with in-process WireMock (integration)". The plan is consistent with this in most places, but it deviates in two places. First, `TC-25`, the "no peer is called" test, uses a hand-written JDK `com.sun.net.httpserver.HttpServer` with an `AtomicInteger` counter instead of WireMock (`plan.md:489`, `plan.md:1176`); WireMock is deferred to cycle 02. Second, the unit tests run `OrderService` on a real `OrderStore` with "no mock" (`plan.md:488`), while the Test structure block of `conventions.md:238` describes unit tests as "isolated function tests, every dependency mocked". Both deviations are reasoned in prose in the Testing strategy. Neither has a row in `### Decisions and simpler alternatives` (`plan.md:1263`–`1266`), which lists only the request body, the stored type, the test selection and the dependencies.
      **Why it may block:** `conventions.md:254` says this section is "the single source of truth" for the test stack. A stand-in server and a real-store unit test that the plan does not record as decisions can be read as unnoticed drift from it. The cycle-02 author would then not know that the `TC-25` test is meant to be replaced by WireMock.
      **How it would be correct:** Add decision rows for both. Row 1 names the `HttpServer` counter as the chosen guard, WireMock as the rejected alternative, and the concrete reason (no peer URL is read in this cycle, and WireMock would be a dependency with nothing to stub). It also states that `TC-25` moves to WireMock in cycle 02. Row 2 states that the `OrderService` unit tests use the real `OrderStore` because it is a plain in-memory map. Alternatively, decide that the plan should use WireMock now, as `conventions.md:259` prescribes.
      **Target phase:** 03-plan

- **AN-02** · convention conflict · Suggested · `plan.md:89`, `plan.md:392`, `plan.md:542`, `plan.md:1008`, `conventions.md:136`
      **The contradiction:** The plan hard-codes the jar name `target/order-service-0.1.0.jar` in the README start and debug commands, the Environment coordinates startup command, and the manual scenario steps (`plan.md:89`, `plan.md:392`, `plan.md:542`, `plan.md:1008`). The Versioning section (`conventions.md:136`–`146`) says the framework bumps `VERSION` at the end of the cycle (a normal cycle bumps the minor part, so `0.1.0` becomes `0.2.0`) and runs the version sync command. The plan's own `[P-BUILD]` item 5 wires that command to `<version>` in `pom.xml`. After the bump the jar is named `order-service-0.2.0.jar`, so the README start command stops working on the merged branch.
      **Why it may block:** The README, which the plan introduces as the "how to build, start, debug" file, goes stale at the first version bump. The copy-paste commands in Environment coordinates break on the next cycle's run.
      **How it would be correct:** Make the jar name independent of the product version. One way is `<finalName>order-service</finalName>` in the `pom.xml` `<build>` block, so the jar is always `target/order-service.jar`. The other is to write `target/order-service-<VERSION>.jar` in the README and in Environment coordinates. A decision is needed on which of the two the plan should use.
      **Target phase:** 03-plan

- **AX-01** · executability · Suggested · `tasks.md:103`, `plan.md:1009`
      **The contradiction:** The start task T062 (`tasks.md:103`) and the matching step in the plan's `E2E infrastructure` section (`plan.md:1009`) poll `curl -fsS http://localhost:8080/health` in `until … do sleep 1; done` with no time limit and no check that the started process is still alive. If `java -jar` fails to start (for example because port `8080` is already taken, which the plan itself names as a prerequisite), the loop never ends and the task never reports a failure. The opposite case also goes unnoticed: a stale instance left on port `8080` answers the health check, so the scenario runs against the wrong process.
      **Why it may block:** The manual `[OPS]` task can hang indefinitely instead of failing, and the scenarios `TS-01` … `TS-07` can run against an old process, so their evidence is not from the jar that was just built.
      **How it would be correct:** The start command should stop after a bounded number of attempts (or seconds) and exit with an error, and it should check that the process recorded in `.service.pid` is alive before accepting the health answer. The same applies to the matching start step in `plan.md:1009`, so the two stay in line.
      **Target phase:** 04-tasks

- **AC-03** · ambiguity · Nice to have · `plan.md:936`
      **The contradiction:** The expected result of `TS-07` step 11 is "`3` — the three `C-1001` orders, the same newest-first sequence as in step 5 even when their `createdAt` values are equal" (`plan.md:936`). The command prints only `jq -r '[.[].createdAt] | length'`, the number of orders, so the promised order cannot be decided from it. This is the same place as `AF-02` below.
      **Why it may block:** It does not block the validation phase: `TC-15` and `TC-23` prove the same-instant ordering with a fixed clock. A reader of the T081 results could believe the manual step tested the ordering rule.
      **How it would be correct:** Either the expected result is reduced to what the command decides (three orders are listed), or the command prints the `orderId` sequence together with the `createdAt` values so that the ordering is decidable, or the step is dropped.
      **Target phase:** 03-plan

- **AF-02** · under-specification · Nice to have · `plan.md:936`
      **The contradiction:** `TS-07` step 11 (list of the same second) says the result is "`3` — the three `C-1001` orders, the same newest-first sequence as in step 5 even when their `createdAt` values are equal" (`plan.md:936`). The command is `jq -r '[.[].createdAt] | length'`, which prints only the number of orders. The text promises a check of the sequence, but the command can decide only the count. It cannot show the order or whether the `createdAt` values are equal. The step labels itself "best effort by hand". The step 5 command already proves the count and the order, so step 11 adds nothing.
      **Why it may block:** It does not block the validation phase. `TC-15` and `TC-23` prove the same-instant ordering with a fixed clock. The manual step can pass without testing the ordering rule, and a reader of the T081 results could believe it was tested. Step 7 of the spec case `M1-1-06` is not decidably covered at the manual level.
      **How it would be correct:** Either the expected result is reduced to what the command decides (three orders are listed), or the command prints the `orderId` sequence together with the `createdAt` values (expected `ORD-0004`, `ORD-0003`, `ORD-0001`) so that the ordering is decidable. The step can also be dropped, because the automated cases carry the proof; then `TS-07` is no longer cited for step 7 of `M1-1-06`.
      **Target phase:** 03-plan

- **AF-03** · under-specification · Nice to have · `plan.md:1265`
      **The contradiction:** The `[P-BUILD]` — dependencies row of the decision table (`plan.md:1265`) justifies only the starters and the actuator. Its "why it is not enough" cell never mentions the two extra build plugins, Spotless and the versions plugin. The injected `Clock` bean of `[P-APP]` (`plan.md:249`) is a new abstraction and has no row either. Both have reasons elsewhere in the plan: the engineering rule of HLD section 7.1, the versioning command, and the testable `createdAt` and same-instant ordering. The table does not record them.
      **Why it may block:** It does not block. A reviewer reading only the decision table cannot see why these were added.
      **How it would be correct:** Add one row for the `Clock` bean (rejected alternative: calling `Instant.now()` directly, which cannot be fixed in tests). Add a sentence to the dependencies row on the two plugins, pointing to the Spotless rule of HLD section 7.1 and the versioning command of `conventions.md`.
      **Target phase:** 03-plan

- **AN-03** · convention conflict · Nice to have · `plan.md:251`, `plan.md:26`, `conventions.md:38`
      **The contradiction:** The Architecture subsection lists `client/package-info.java` as the cycle's content of the `client` layer (`plan.md:251`–`252`). The only planned section that creates that file, `[P-APP]`, carries `Layer: —` (the bootstrap, outside the four layers). No planned section has `Layer: client`. The Architecture table of `conventions.md` (`conventions.md:38`–`48`) defines `client` as a layer of its own.
      **Why it may block:** It is a traceability gap only. A reader tracing the `client` layer from the architecture table to a planned change finds no entry for it. Nothing is wrong at run time.
      **How it would be correct:** Move `client/package-info.java` into its own small entry with `Layer: client`. Alternatively, state in `[P-APP]` that this one file belongs to the `client` layer.
      **Target phase:** 03-plan

- **AN-04** · convention conflict · Nice to have · `conventions.md:24`, `conventions.md:339`, `plan.md:243`, `plan.md:253`
      **The contradiction:** The plan takes the formatter (`spotless-maven-plugin` with google-java-format) and the engineering rules (health, build info, JSON log lines, startup line) from "HLD section 7.1" (`plan.md:243`, `plan.md:253`). `conventions.md` registers no HLD (`HLD: —`, `conventions.md:24`). The HLD lives only in Confluence, which `docs/test-LLD.md:8` points to. The Naming conventions section (`conventions.md:339`, `Files: kebab-case`) has no Java entry, although the plan's Java files are PascalCase (`OrderService.java`, `*Test.java`).
      **Why it may block:** It does not block. The authority for the formatter and the Java file naming sits outside the registered project references, so a later review cannot check them against `conventions.md`.
      **How it would be correct:** Register the HLD address in the project references, and add a Java line to the naming conventions (PascalCase class files, `*Test.java` tests). This is a `conventions.md` update through `/as-project-setup`, not a plan edit.
      **Target phase:** 00-project-setup

- **AX-02** · executability · Nice to have · `tasks.md:93`, `plan.md:400`
      **The contradiction:** The plan's `[P-CONVENTIONS]` section (`plan.md:400`) says the three `planned —` rows must become real commands. The check task T060 (`tasks.md:93`, `! grep -n 'planned — mvn' conventions.md`) only proves that the text `planned — mvn` is gone. It also passes if T059 deleted the rows instead of replacing them, or if they were never there. Nothing in the task list verifies that the new commands are present.
      **Why it may block:** The cycle can close with the gate configuration silently missing the unit, integration and `versions:set` commands, and the later validation and version bump would then find no command to run.
      **How it would be correct:** T060 should also check the positive form, that the real commands are present in the sections named by `plan.md:400`–`402`, for example with a `grep -n` for each command that must match.
      **Target phase:** 04-tasks

- **AX-03** · executability · Nice to have · `plan.md:1222`, `plan.md:147`, `tasks.md:20`
      **The contradiction:** The `Execution order` list (`plan.md:1222`) tells the implementer to create, under `[P-BUILD]`, "the Maven build, `VERSION`, the formatting configuration". The `[P-BUILD]` section (`plan.md:147`–`149`) lists only `pom.xml` as affected, and task T001 (`tasks.md:20`) creates only `pom.xml`. The formatting rules live inline in the `spotless-maven-plugin` block of the pom, and `VERSION` already exists in the repository root. So no task creates a separate formatting file.
      **Why it may block:** An implementer following the execution order may look for or create a formatting file that no task or pom section needs, and the step gets lost or repeated.
      **How it would be correct:** The execution order should say only "create the Maven build (`pom.xml`, with the formatting configuration inline)", and it should note that `VERSION` is an existing file read by the build.
      **Target phase:** 03-plan

#### Fix

- **Target phase:** none · **Fixing agent:** none · **Regenerated phases:** none · **What came out:** no fixer was started: the iteration has no `Must fix` item, and the user asked for none of the `Suggested` / `Nice to have` items.
- **Questions:** there were none
- **Result:** PASS

## Coverage of the approved plan

| Requirement | Plan sections | Tasks | Covered | Note |
|---|---|---|---|---|
| `DoD-01` — A valid request to `POST /api/v1/orders` is answered `201` with a … | `[P-API]`, `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T009, T010, T011, T012, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-02` — With M2 and M3 neither configured nor reachable, a valid request is … | `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]` | T002, T005, T006, T007, T009, T010, T014, T015, T034, T035, T036, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056 | ✓ | |
| `DoD-03` — Saved orders get the ids `ORD-0001`, `ORD-0002`, `ORD-0003`, … in the … | `[P-DOMAIN]`, `[P-STORE]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T008, T009, T010, T011, T012, T013, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056 | ✓ | |
| `DoD-04` — Every input of the case table of `M1-1-02` (missing, `null`, wrong … | `[P-API]`, `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T009, T010, T011, T012, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-05` — A second request for a line that has an `ACCEPTED` order is answered … | `[P-API]`, `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T009, T010, T011, T012, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-06` — `GET /api/v1/orders/{orderId}` of an existing order returns `200` and … | `[P-API]`, `[P-DOMAIN]`, `[P-STORE]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T008, T009, T010, T011, T012, T013, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-07` — `GET /api/v1/orders/{orderId}` of an unknown or malformed id returns … | `[P-API]`, `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T009, T010, T011, T012, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-08` — `GET /api/v1/orders?customerId=C-1001` returns `200` with only that … | `[P-API]`, `[P-DOMAIN]`, `[P-STORE]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T008, T009, T010, T011, T012, T013, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |
| `DoD-09` — `GET /api/v1/orders` returns `200` and `[]` for a valid customer id … | `[P-API]`, `[P-DOMAIN]`, `[P-TEST-INT]`, `[P-TEST-SUITE]`, `[P-TEST-UNIT]` | T002, T005, T006, T007, T009, T010, T011, T012, T014, T015, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T034, T035, T036, T041, T042, T043, T044, T046, T047, T048, T049, T050, T051, T052, T053, T054, T055, T056, T061, T062, T063, T064, T065, T066, T067, T068, T069, T070, T071, T072, T073, T074, T075, T076, T077, T078, T079, T080, T081, T082, T083 | ✓ | |

**Supporting plan sections (not tied to one DoD)**

| Plan section | Tasks | Note |
|---|---|---|
| `[P-APP]` | T037, T038, T039, T040 | the engineering rules of HLD section 7.1 (health, build info, JSON log lines, startup line) and the clock for DoD-01 and DoD-08 |
| `[P-CONVENTIONS]` | T059, T060 | the build system of the cycle ([P-BUILD]) |
| `[P-README]` | T058 | the first README of a new component |
| `[P-BUILD]` | T001, T003, T004, T016, T033, T045, T057 | the build system of the cycle (the design input) that runs the tests proving DoD-01 … DoD-09 |

**Requirements beyond `DoD-NN`:** one gap, and it is `AC-01` (the rule that unlisted request fields are ignored has no acceptance point and no test). `DoD-10` (the end-to-end scenario on the deployed service) is outside this cycle, with a stated reason in the plan.

## Legend

_Identifiers: `G` = mechanical gate · `AF` = duplication and under-specification · `AC` = ambiguity and coverage · `AN` = convention conflict · `AX` = executability._

_Severity: `Must fix` — mandatory, fixed without asking · `Suggested` — a suggested fix that may block · `Nice to have` — a non-blocking refinement._

_`Must fix` criteria: `MK1` coverage gap · `MK2` contradicting specifics · `MK3` unexecutable task · `MK4` unprovable done · `MK5` violation of a mandatory rule · `MK6` dangerous operation without protection._
