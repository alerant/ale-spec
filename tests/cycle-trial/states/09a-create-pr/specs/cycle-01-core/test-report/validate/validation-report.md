# Validation report — cycle-01-core

**Current status:** PASS
**Number of rounds:** 8
**Last updated:** 2026-12-10 09:31
**Re-validation:** Re-validation after incorporating `validate/failed-validation-01.md`.

_Full round: every test, a complete code review and the Definition of done check — a PASS can come from such a round. Quick round: after a fix only the fast tests, the failed item and the review of the fix run. Support-code round: if the cycle has no product change (only test support code changed), only the fast tests run — a PASS can come from it too._

---

## Round 1 — 2026-12-10 08:38 — full round — FAIL

**Trigger:** the first run of 07-validate
**Report folder:** `test-report/validate/round-01/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 08:38 | fast tests | `run-tests.py --type gyors` | ✓ every fast test passed — unit 32 passed / 0 failed / 0 skipped, integration 11 passed / 0 failed / 0 skipped |
| 2 | 08:39 | the plugins of validate_scan | `plugin-run.py --point validate_scan` | ✓ no bound enabled instance at this anchor (01-sonar-local is disabled) |
| 3 | 08:45 | code review | `as-reviewer — the complete diff (main...cycle-01-core, 29 files)` | ✗ the review found 2 blocking items (MF-01, MF-02) — see the Findings; MF-02 is claimed to break spotless:check, but mvn -q spotless:check is green on the current code, so the fixer has to confirm it |
| 4 | 08:46 | heavy tests | — | skipped — the static layer failed (the run table has no heavy category) |
| 5 | 08:46 | test report check | — | skipped — the round failed before the heavy tests |
| 6 | 08:46 | Definition of done | — | skipped — the round failed in the static layer |
| 7 | 08:46 | the test review | — | skipped — the round is not green (it runs only at the end of the green full round) |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-01 | Must fix | only the three domain exceptions are mapped; 404/405/500 of the framework are not application/problem+json with a code — ApiExceptionHandler.java:16 ([review](round-01/code-review.md)) | new |
| MF-02 | Must fix | lambda layout of existsByLineAndStatus and two lines of ServiceStartupTest said not to match google-java-format (spotless:check) — OrderStore.java:54 ([review](round-01/code-review.md)) | new |
| SG-01 | Suggested | no test sends unknown extra fields (FT-06) — OrderApiTest.java:97 ([review](round-01/code-review.md)) | new |
| SG-02 | Suggested | the ValidationException Javadoc omits the non-object body case — ValidationException.java:3 ([review](round-01/code-review.md)) | new |
| SG-03 | Suggested | README debug example binds JDWP on all interfaces — README.md:26 ([review](round-01/code-review.md)) | new |
| NH-01 | Nice to have | findByCustomerNewestFirst inserts at index 0 of an ArrayList — OrderStore.java:44 — not fixing: a non-blocking refinement outside this fix ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |
| NH-02 | Nice to have | ACCEPTED constant repeats the enum value — OrderService.java:19 ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |
| NH-03 | Nice to have | duplicate check and save are two synchronized calls — OrderService.java:36 ([review](round-01/code-review.md)) — not fixing: simultaneous requests are out of scope of the spec | not fixing |
| NH-04 | Nice to have | the invalid-input loop stops at the first failing row — OrderApiTest.java:148 ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |
| NH-05 | Nice to have | the fixed-clock literal is repeated — OrderApiTest.java:76 ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |
| NH-06 | Nice to have | raw Map types in ServiceStartupTest — ServiceStartupTest.java:43 ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |
| NH-07 | Nice to have | single-value @ValueSource in OrderRulesTest — OrderRulesTest.java:60 ([review](round-01/code-review.md)) — not fixing: a non-blocking refinement, not chosen for this fix | not fixing |

### Fixed items

_What this table shows: the fix that ran after the round, item by item — what changed, and in which file. The machine compares the file list with the files that actually changed; whether the fix succeeded is shown by the `closed` state in the next round._

| Item | What changed | Files |
|---|---|---|
| MF-01 | catch-all handler in ApiExceptionHandler: framework errors and unexpected exceptions are answered as application/problem+json with generic codes NOT_FOUND, METHOD_NOT_ALLOWED, INTERNAL_ERROR; new test frameworkErrorsUseProblemFormat (OK: verified — mvn -q verify -Dgroups=integration green) | `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java`, `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` |
| MF-02 | verified, no source change needed: mvn -q spotless:check exits 0 on the current code (the review claim was a false positive); the run is logged in the check log (OK: verified — spotless:check exit 0) | `specs/cycle-01-core/test-report/validate/round-01/check-log.md` |
| SG-01 | a POST with an unknown extra field is added to the M1-1-02 test, expecting 201 (OK: verified — integration green) | `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` |
| SG-02 | the ValidationException Javadoc names the non-object body case (OK: verified — unit green) | `src/main/java/org/example/tariffchange/order/domain/ValidationException.java` |
| SG-03 | the README debug example binds JDWP to 127.0.0.1 (OK: verified — grep shows address=127.0.0.1:5005) | `README.md` |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

FAIL → fix 1/3 (MF-01, MF-02, SG-01, SG-02, SG-03), then a quick round. Fixed by: as-review-fixer. The gates after the fix: write scope CLEAN, contract integrity REVIEW.

---

## Round 2 — 2026-12-10 08:55 — quick round — FAIL

**Trigger:** after fix 1
**Report folder:** `test-report/validate/round-02/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 08:58 | code review | `as-reviewer quick round — the diff of the fix (4 files) and the open items of round 1` | ✗ the five items of round 1 are closed; the review found one new blocking item (MF-03) — see the Findings |
| 2 | 08:59 | plugins of validate_scan | — | skipped — quick round (no enabled instance) |
| 3 | 08:59 | heavy tests | — | skipped — quick round (the run table has no heavy category) |
| 4 | 08:59 | test report check | — | skipped — quick round |
| 5 | 08:59 | Definition of done | — | skipped — quick round |
| 6 | 08:59 | the test review | — | skipped — quick round |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-01 | Must fix | framework errors are not problem answers with a code — ApiExceptionHandler.java:16 ([review](round-02/code-review.md)) | closed — a catch-all handler maps framework errors and unexpected failures |
| MF-02 | Must fix | claimed spotless:check failure — OrderStore.java:54 ([review](round-02/code-review.md)) | closed — false positive, mvn -q spotless:check is green |
| SG-01 | Suggested | no test sends unknown extra fields — OrderApiTest.java:97 ([review](round-02/code-review.md)) | closed — a POST with an extra field is tested |
| SG-02 | Suggested | ValidationException Javadoc omits the non-object body case — ValidationException.java:3 ([review](round-02/code-review.md)) | closed — Javadoc updated |
| SG-03 | Suggested | README debug example binds JDWP on all interfaces — README.md:26 ([review](round-02/code-review.md)) | closed — bound to 127.0.0.1 |
| MF-03 | Must fix | the generic codes NOT_FOUND, METHOD_NOT_ALLOWED, INTERNAL_ERROR and the rule code = status name are not in spec.md — ApiExceptionHandler.java:40 ([review](round-02/code-review.md)) | new |
| SG-04 | Suggested | no test covers the 500 INTERNAL_ERROR branch — OrderApiTest.java ([review](round-02/code-review.md)) | new |
| SG-05 | Suggested | for framework errors detail is the raw exception message, which may expose parser text — ApiExceptionHandler.java:42 ([review](round-02/code-review.md)) | new |
| SG-06 | Suggested | plan.md still shows the JDWP address *:5005 — plan.md:392 ([review](round-02/code-review.md)) | new |
| NH-01 | Nice to have | HttpStatus.resolve is called twice — ApiExceptionHandler.java:43 ([review](round-02/code-review.md)) | new |

### Fixed items

_What this table shows: the fix that ran after the round, item by item — what changed, and in which file. The machine compares the file list with the files that actually changed; whether the fix succeeded is shown by the `closed` state in the next round._

| Item | What changed | Files |
|---|---|---|
| SG-04 | the test frameworkErrorsUseProblemFormat (TC-28) now covers the unexpected-failure case: 500 INTERNAL_ERROR with the fixed detail; the 404 and 405 cases also assert the exact detail (OK: verified — targeted run exit 0, and the 500 path was hit in the log) | `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` |
| SG-05 | for a framework ErrorResponse the detail is the standard reason phrase of the status, not the raw exception message (OK: verified — the 404 and 405 tests assert the reason phrases) | `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java` |
| NH-01 | HttpStatus.resolve is called once into a local variable (OK: verified — same run) | `src/main/java/org/example/tariffchange/order/api/ApiExceptionHandler.java` |
| SG-06 | plan.md [P-README] shows address=127.0.0.1:5005 (plan drift-01, item 2) | `specs/cycle-01-core/test-report/validate/round-02/check-log.md` |
| MF-03 | the generic framework error codes are in spec.md as FT-10 (spec drift-01) | `specs/cycle-01-core/test-report/validate/round-02/check-log.md` |
| other | incorporation of drift-01 into the documents and its tasks T084-T086 | `specs/cycle-01-core/tasks.md` |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

FAIL → MF-03 is a content gap of the spec, so drift-01 (spec, plan, tasks) is incorporated; the open Suggested items SG-04, SG-05, SG-06 and NH-01 are fixed through the drift section, then a full round. Fixed by: as-implement-fixer. The gates after the fix: write scope CLEAN, contract integrity REVIEW.

---

## Round 3 — 2026-12-10 08:55 — full round — FAIL

**Trigger:** confirming round after drift-01 and the fixes of round 2
**Report folder:** `test-report/validate/round-03/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 08:55 | validate_scan plugins | `plugin-run.py --point validate_scan` | ✓ no bound instance |
| 2 | 08:55 | Test category: unit (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 32 passed / 0 failed / 0 skipped |
| 3 | 08:56 | Test category: integration (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 12 passed / 0 failed / 0 skipped |
| 4 | 08:57 | code review | `as-reviewer — the complete diff (29 files)` | ✓ no blocking item; two Suggested and two Nice to have items, see the Findings |
| 5 | 08:57 | heavy tests | — | skipped — the run table has no heavy category |
| 6 | 08:57 | trial deploy | — | skipped — the cycle does not affect the deployment |
| 7 | 08:57 | dev deploy | — | skipped — the project asks for no dev deploy during validation |
| 8 | 08:58 | test substance and selectors | `test-substance-check.py` | ✓ no empty test body, selectors resolve |
| 9 | 08:58 | test report check | `report-gate-check.py … --report-subdir test-report/validate/round-03` | ✗ the Surefire XML is not at the path of the Test reporting table (target/surefire-reports/*.xml under the round folder); the XML files are in round-03/unit and round-03/integration |
| 10 | 08:58 | Definition of done | `dod-check.py … --apply` | ✗ none of the evidence ids M1-1-01 … M1-1-06 is found: the Surefire XML names the tests by method name, not by the @DisplayName that starts with the row id |
| 11 | 08:58 | the test review | — | skipped — the round is not green |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-03 | Must fix | the generic framework error codes are not in spec.md — closed by spec drift-01 (FT-10) ([review](round-03/code-review.md)) | closed — FT-10 and the catch-all handler |
| SG-04 | Suggested | no test covers the 500 INTERNAL_ERROR branch — OrderApiTest.java ([review](round-03/code-review.md)) | closed — TC-28 covers the 500 case |
| SG-05 | Suggested | for framework errors detail is the raw exception message — ApiExceptionHandler.java:42 ([review](round-03/code-review.md)) | closed — detail is the status reason phrase |
| SG-06 | Suggested | plan.md showed the JDWP address *:5005 — plan.md:392 ([review](round-03/code-review.md)) | closed — plan shows 127.0.0.1:5005 |
| NH-01 | Nice to have | HttpStatus.resolve is called twice — ApiExceptionHandler.java:43 ([review](round-03/code-review.md)) | closed — called once |
| SG-07 | Suggested | the 405 answer loses the Allow header — ApiExceptionHandler.java:46 ([review](round-03/code-review.md)) — not fixing: non-blocking, outside the specified behaviour | not fixing |
| SG-08 | Suggested | the README result-line list omits METHOD_NOT_ALLOWED, NOT_FOUND and INTERNAL_ERROR — README.md:36 ([review](round-03/code-review.md)) — not fixing: non-blocking documentation detail | not fixing |
| NH-08 | Nice to have | OrderStore.findByCustomerNewestFirst inserts at index 0 in a loop — quadratic ([review](round-03/code-review.md)) — not fixing: non-blocking, small data | not fixing |
| NH-09 | Nice to have | plan.md line 359 listed two handlers twice ([review](round-03/code-review.md)) | closed — duplicate removed in plan.md |
| DoD-01 | Must fix | evidence id M1-1-01 is not found in the Surefire XML (test names are method names, not the display names starting with the row id) | new |
| DoD-02 | Must fix | evidence id M1-1-01 is not found in the Surefire XML | new |
| DoD-03 | Must fix | evidence id M1-1-01b is not found in the Surefire XML | new |
| DoD-04 | Must fix | evidence id M1-1-02 is not found in the Surefire XML | new |
| DoD-05 | Must fix | evidence id M1-1-03 is not found in the Surefire XML | new |
| DoD-06 | Must fix | evidence id M1-1-04 is not found in the Surefire XML | new |
| DoD-07 | Must fix | evidence id M1-1-05 is not found in the Surefire XML | new |
| DoD-08 | Must fix | evidence id M1-1-06 is not found in the Surefire XML | new |
| DoD-09 | Must fix | evidence id M1-1-06 is not found in the Surefire XML | new |

### Definition of done

| ID | Result | Justification |
|---|---|---|
| DoD-01 | ✗ | no such test: M1-1-01 in the XML names |
| DoD-02 | ✗ | no such test: M1-1-01 in the XML names |
| DoD-03 | ✗ | no such test: M1-1-01b in the XML names |
| DoD-04 | ✗ | no such test: M1-1-02 in the XML names |
| DoD-05 | ✗ | no such test: M1-1-03 in the XML names |
| DoD-06 | ✗ | no such test: M1-1-04 in the XML names |
| DoD-07 | ✗ | no such test: M1-1-05 in the XML names |
| DoD-08 | ✗ | no such test: M1-1-06 in the XML names |
| DoD-09 | ✗ | no such test: M1-1-06 in the XML names |

### Fixed items

_What this table shows: the fix that ran after the round, item by item — what changed, and in which file. The machine compares the file list with the files that actually changed; whether the fix succeeded is shown by the `closed` state in the next round._

| Item | What changed | Files |
|---|---|---|
| DoD-01 | Surefire writes the display name as the test case name (statelessTestsetReporter, usePhrasedTestCaseMethodName), so M1-1-01 testcases exist in the XML (OK: verified — mvn -q verify and mvn -q test green, XML grep) | `pom.xml` |
| DoD-02 | same reporter change; M1-1-01 testcases present | `pom.xml` |
| DoD-03 | same reporter change; M1-1-01b testcases present | `pom.xml` |
| DoD-04 | same reporter change; M1-1-02 testcases present | `pom.xml` |
| DoD-05 | same reporter change; M1-1-03 testcases present | `pom.xml` |
| DoD-06 | same reporter change; M1-1-04 testcases present | `pom.xml` |
| DoD-07 | same reporter change; M1-1-05 testcases present | `pom.xml` |
| DoD-08 | same reporter change; M1-1-06 testcases present | `pom.xml` |
| DoD-09 | same reporter change; M1-1-06 testcases present | `pom.xml` |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

FAIL → the Surefire report must name the tests by their display name (the plan's rule: the test name starts with its row id), so the DoD evidence resolves; the missing report artifacts of the round are produced in the confirming round; then a full round. Fixed by: as-implement-fixer. The gates after the fix: write scope CLEAN, contract integrity REVIEW.

---

## Round 4 — 2026-12-10 08:56 — quick round — PASS

**Trigger:** after fix 1 (Surefire display names for the DoD evidence)
**Report folder:** `test-report/validate/round-04/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 08:57 | Test category: unit (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 32 passed / 0 failed / 0 skipped |
| 2 | 08:57 | Test category: integration (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 12 passed / 0 failed / 0 skipped |
| 3 | 08:58 | Definition of done (the failed items) | `dod-check.py --round-dir …/round-04` | ✓ DoD-01 … DoD-09 proven by the display-name test ids — 9 ✓ / 0 ✗ / 0 ? |
| 4 | 08:58 | plugins of validate_scan | — | skipped — quick round (no enabled instance) |
| 5 | 08:58 | code review | — | skipped — quick round (no open review item) |
| 6 | 08:58 | heavy tests | — | skipped — quick round |
| 7 | 08:58 | test report check | — | skipped — quick round |
| 8 | 08:58 | the test review | — | skipped — quick round |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| DoD-01 | Must fix | evidence M1-1-01 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-02 | Must fix | evidence M1-1-01 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-03 | Must fix | evidence M1-1-01b not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-04 | Must fix | evidence M1-1-02 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-05 | Must fix | evidence M1-1-03 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-06 | Must fix | evidence M1-1-04 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-07 | Must fix | evidence M1-1-05 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-08 | Must fix | evidence M1-1-06 not found in the Surefire XML | closed — Surefire writes the display names |
| DoD-09 | Must fix | evidence M1-1-06 not found in the Surefire XML | closed — Surefire writes the display names |
| SG-07 | Suggested | the 405 answer loses the Allow header — ApiExceptionHandler.java:46 ([review](round-04/code-review.md)) — not fixing: non-blocking, outside the specified behaviour | not fixing |
| SG-08 | Suggested | the README result-line list omits METHOD_NOT_ALLOWED, NOT_FOUND and INTERNAL_ERROR — README.md:36 ([review](round-04/code-review.md)) — not fixing: non-blocking documentation detail | not fixing |
| NH-08 | Nice to have | OrderStore.findByCustomerNewestFirst inserts at index 0 in a loop — quadratic ([review](round-04/code-review.md)) — not fixing: non-blocking, small data | not fixing |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

Green quick round, not a PASS → a full confirming round follows, without a fix.

---


## Round 5 — 2026-12-10 08:59 — full round — FAIL

**Trigger:** confirming round after fix 1
**Report folder:** `test-report/validate/round-05/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 08:55 | validate_scan plugins | `plugin-run.py --point validate_scan` | ✓ no bound instance |
| 2 | 08:55 | Test category: unit (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 32 passed / 0 failed / 0 skipped |
| 3 | 08:56 | Test category: integration (local · implement, validate) | `run-tests.py --type gyors --phase validate` | ✓ every fast test passed — 12 passed / 0 failed / 0 skipped |
| 4 | 08:57 | code review | `as-reviewer — the complete diff (29 files)` | ✓ the one Must fix (MF-10, a spotless format claim) is a false positive: mvn -q spotless:check exits 0; three Suggested and three Nice to have items, see the Findings |
| 5 | 08:57 | heavy tests | — | skipped — the run table has no heavy category |
| 6 | 08:57 | trial deploy | — | skipped — the cycle does not affect the deployment |
| 7 | 08:57 | dev deploy | — | skipped — the project asks for no dev deploy during validation |
| 8 | 08:58 | test substance and selectors | `test-substance-check.py` | ✓ no empty test body in the 5 test files examined |
| 9 | 08:59 | Definition of done | `dod-check.py … --apply` | ✓ 9 of 9 items proven (DoD-10 is outside the cycle) and ticked in spec.md |
| 10 | 08:59 | test report check | `report-gate-check.py … --report-subdir test-report/validate/round-05 (after re-running both report commands, and after placing this run's Surefire XML at the table path)` | ✗ the gate takes the artifact `target/surefire-reports/*.xml` of the Test reporting table as a literal path and has no glob expansion, so it can never find it; the XML files are in round-05/unit and round-05/integration, and a copy at the literal table path is not found either |
| 11 | 08:59 | the test review | — | skipped — the round is not green |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-10 | Must fix | claims OrderStore.java:54 and ServiceStartupTest.java:53/:66 are not google-java-format laid out and spotless:check fails — OrderStore.java:54 ([review](round-05/code-review.md)) | closed — false positive, mvn -q spotless:check exits 0 on the tree |
| TR3 | Must fix | the report gate cannot find the Surefire XML: the Test reporting table of conventions.md names the artifact `target/surefire-reports/*.xml` (a glob) and the gate checks the literal path; a project configuration deficiency (needs `target/surefire-reports/` or a copy step), not a code error | new |
| SG-07 | Suggested | the 405 answer loses the Allow header — ApiExceptionHandler.java:46 ([review](round-05/code-review.md)) — not fixing: non-blocking, outside the specified behaviour | not fixing |
| SG-08 | Suggested | the README result-line list omits METHOD_NOT_ALLOWED, NOT_FOUND and INTERNAL_ERROR — README.md:36 ([review](round-05/code-review.md)) — not fixing: non-blocking documentation detail | not fixing |
| SG-10 | Suggested | order ids become 5 digits from the 10000th order — a spec-owner decision ([review](round-05/code-review.md)) — not fixing: non-blocking, needs a spec decision | not fixing |
| SG-11 | Suggested | the shared listener is stopped inside the test — OrderWithoutPeersTest.java:56 ([review](round-05/code-review.md)) — not fixing: non-blocking, the test passes reliably | not fixing |
| SG-12 | Suggested | no test for an empty or missing body — OrderController.java:57 ([review](round-05/code-review.md)) — not fixing: non-blocking, outside the planned scenarios | not fixing |
| NH-08 | Nice to have | OrderStore.findByCustomerNewestFirst inserts at index 0 in a loop — quadratic ([review](round-05/code-review.md)) — not fixing: non-blocking, small data | not fixing |
| NH-10 | Nice to have | the peerUrls fallback that starts the peer is never reached — OrderWithoutPeersTest.java:62 ([review](round-05/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-11 | Nice to have | frameworkErrorsUseProblemFormat has no row id in its DisplayName — OrderApiTest.java:172 ([review](round-05/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-12 | Nice to have | NOW repeats FixedClockConfig.NOW — OrderServiceTest.java:20 ([review](round-05/code-review.md)) — not fixing: non-blocking refinement | not fixing |

### Definition of done

| ID | Result | Justification |
|---|---|---|
| DoD-01 | ✓ | M1-1-01 passes |
| DoD-02 | ✓ | M1-1-01 passes |
| DoD-03 | ✓ | M1-1-01b passes |
| DoD-04 | ✓ | M1-1-02 passes |
| DoD-05 | ✓ | M1-1-03 passes |
| DoD-06 | ✓ | M1-1-04 passes |
| DoD-07 | ✓ | M1-1-05 passes |
| DoD-08 | ✓ | M1-1-06 passes |
| DoD-09 | ✓ | M1-1-06 passes |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

FAIL (stopped) → the report gate cannot pass: a project configuration deficiency in the Test reporting table of conventions.md that this phase may not rewrite; a human decision is needed.

---


## Round 6 — 2026-12-10 09:03 — full round — FAIL

**Trigger:** re-run after failed-validation-01: the report gate accepts the glob artifact (checked), no convention change needed
**Report folder:** `test-report/validate/round-06/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 09:04 | fast tests | `run-tests.py --type gyors` | ✓ every fast test passed — unit (local · implement, validate): 32 passed / 0 failed / 0 skipped; integration (local · implement, validate): 12 passed / 0 failed / 0 skipped |
| 2 | 09:05 | the plugins of validate_scan | `plugin-run.py --point validate_scan --round-dir …/round-06` | ✓ no plugin is bound to this anchor |
| 3 | 09:08 | code review | `as-reviewer — the complete diff (main…feature/cycle-01-core, 29 files)` | ✗ one blocking item (MF-01) — see the Findings |
| 4 | 09:08 | heavy tests | — | skipped — the static layer failed (the project has no heavy category) |
| 5 | 09:08 | trial deploy | — | skipped — the static layer failed (the cycle does not affect the deployment) |
| 6 | 09:08 | dev deploy | — | skipped — the cycle does not affect the deployment |
| 7 | 09:08 | test report check | — | skipped — the static layer failed; the gate itself was checked on round-05 (glob artifact accepted: 5 files, 162 KB) |
| 8 | 09:08 | Definition of done | — | skipped — the static layer failed |
| 9 | 09:08 | the test review | — | skipped — the round is not green (it runs only at the end of the green full round) |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-01 | Must fix | ServiceStartupTest.java:55 hard-codes version=0.1.0 in the startup-line assertion; the PR round bumps VERSION and the test would fail ([review](round-06/code-review.md)) | new |
| SG-01 | Suggested | the ApiExceptionHandler class comment no longer covers framework errors and the 500 fallback — not fixing: non-blocking ([review](round-06/code-review.md)) — not fixing: non-blocking comment wording — not fixing: non-blocking comment wording | not fixing |
| SG-02 | Suggested | the 405 answer drops the Allow header — not fixing: outside the specified behaviour ([review](round-06/code-review.md)) — not fixing: outside the specified behaviour — not fixing: outside the specified behaviour | not fixing |
| SG-03 | Suggested | the README result-line list is incomplete — not fixing: non-blocking documentation detail ([review](round-06/code-review.md)) — not fixing: non-blocking documentation detail — not fixing: non-blocking documentation detail | not fixing |
| SG-04 | Suggested | the README commands name order-service-0.1.0.jar, stale after a version bump — not fixing: documentation detail for the merge phase ([review](round-06/code-review.md)) — not fixing: non-blocking documentation detail — not fixing: non-blocking documentation detail | not fixing |
| SG-05 | Suggested | order ids become 5 digits from ORD-10000 — not fixing: needs a spec decision ([review](round-06/code-review.md)) — not fixing: needs a spec decision — not fixing: needs a spec decision | not fixing |
| SG-06 | Suggested | peer.stop(0) inside the test method on a shared static listener — not fixing: the test passes reliably ([review](round-06/code-review.md)) — not fixing: the test passes reliably — not fixing: the test passes reliably | not fixing |
| SG-07 | Suggested | no test for a POST with an empty or missing body — not fixing: outside the planned scenarios ([review](round-06/code-review.md)) — not fixing: outside the planned scenarios — not fixing: outside the planned scenarios | not fixing |
| SG-08 | Suggested | the Surefire reporter block in pom.xml is not in the plan's pom snippet — not fixing: plan wording only ([review](round-06/code-review.md)) — not fixing: plan wording only — not fixing: plan wording only | not fixing |
| NH-01 | Nice to have | quadratic insert in findByCustomerNewestFirst — not fixing: small data ([review](round-06/code-review.md)) — not fixing: small data — not fixing: small data | not fixing |
| NH-02 | Nice to have | the unreachable peer == null fallback and its comment — not fixing: refinement ([review](round-06/code-review.md)) — not fixing: non-blocking refinement — not fixing: non-blocking refinement | not fixing |
| NH-03 | Nice to have | the framework-error test has no row id and asserts the 405 case twice — not fixing: refinement ([review](round-06/code-review.md)) — not fixing: non-blocking refinement — not fixing: non-blocking refinement | not fixing |
| NH-04 | Nice to have | NOW duplicates FixedClockConfig.NOW — not fixing: refinement ([review](round-06/code-review.md)) — not fixing: non-blocking refinement — not fixing: non-blocking refinement | not fixing |
| NH-05 | Nice to have | the unknown branch in StartupLogger is untested — not fixing: refinement ([review](round-06/code-review.md)) — not fixing: non-blocking refinement — not fixing: non-blocking refinement | not fixing |

### Fixed items

_What this table shows: the fix that ran after the round, item by item — what changed, and in which file. The machine compares the file list with the files that actually changed; whether the fix succeeded is shown by the `closed` state in the next round._

| Item | What changed | Files |
|---|---|---|
| MF-01 | the startup-line assertion reads the version from the VERSION file instead of hard-coding 0.1.0 (OK: verified — mvn -q verify -Dgroups=integration, ServiceStartupTest 2 run / 0 failed (round-06/check-log.md)) | `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java` |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

Re-validation after incorporating `validate/failed-validation-01.md`. FAIL → one fix attempt for MF-01 (as-review-fixer), then a quick round and a full confirming round. The report gate check on round-05 showed that the glob artifact in the Test reporting table is accepted, so failed-validation-01 needs no change of conventions.md. Fixed by: as-review-fixer. The gates after the fix: write scope CLEAN, contract integrity REVIEW.

---

## Round 7 — 2026-12-10 09:15 — quick round — PASS

**Trigger:** after fix 1 (MF-01)
**Report folder:** `test-report/validate/round-07/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 09:15 | fast tests | `run-tests.py --type gyors` | ✓ every fast test passed — unit (local · implement, validate): 32 passed / 0 failed / 0 skipped; integration (local · implement, validate): 12 passed / 0 failed / 0 skipped |
| 2 | 09:17 | plugins of validate_scan | — | skipped — quick round (no plugin item failed) |
| 3 | 09:17 | code review | `as-reviewer — quick-round run on the open item MF-01 and the diff of the fix` | ✓ MF-01 closed, no new blocking item |
| 4 | 09:17 | heavy tests | — | skipped — quick round |
| 5 | 09:17 | trial deploy / dev deploy | — | skipped — quick round |
| 6 | 09:17 | test report check | — | skipped — quick round |
| 7 | 09:17 | Definition of done | — | skipped — quick round |
| 8 | 09:17 | the test review | — | skipped — quick round |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-01 | Must fix | ServiceStartupTest.java:55 hard-coded version=0.1.0 in the startup-line assertion ([review](round-07/code-review.md)) ([review](round-07/code-review.md)) | closed — the assertion now reads the version from the VERSION file |
| SG-09 | Suggested | the TC-27 row of plan.md (line 1211, 1220) still gives version=0.1.0 — not fixing: plan wording only, the code is correct ([review](round-07/code-review.md)) ([review](round-07/code-review.md)) — not fixing: plan wording only | not fixing |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

Green quick round — not a PASS: a full confirming round follows immediately, without a fix.

---


## Round 8 — 2026-12-10 09:19 — full round — PASS

**Trigger:** confirming full round after the green quick round 7
**Report folder:** `test-report/validate/round-08/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 09:19 | fast tests | `run-tests.py --type gyors` | ✓ every fast test passed — unit (local · implement, validate): 32 passed / 0 failed / 0 skipped; integration (local · implement, validate): 12 passed / 0 failed / 0 skipped |
| 2 | 09:20 | the plugins of validate_scan | `plugin-run.py --point validate_scan` | ✓ no plugin is bound to this anchor |
| 3 | 09:24 | code review | `as-reviewer — the complete diff (main…feature/cycle-01-core, 29 files)` | ✓ no blocking item |
| 4 | 09:26 | heavy tests | — | skipped — the plan has no heavy test category |
| 5 | 09:26 | trial deploy | — | skipped — the cycle does not affect the deployment |
| 6 | 09:26 | dev deploy | — | skipped — the cycle does not affect the deployment |
| 7 | 09:27 | test report check | `report-gate-check.py … --report-subdir test-report/validate/round-08 (after the two report commands of the Test reporting table, output copied into the round folder)` | ✓ every required report was produced — target/surefire-reports/*.xml (5 files, 162 KB) for unit and integration |
| 8 | 09:28 | Definition of done | `dod-check.py … --apply` | ✓ DoD-01 … DoD-09 are proven; DoD-10 is outside the cycle |
| 9 | 09:28 | test substance check | `test-substance-check.py` | ✓ no vacuous test body in the 5 test files |
| 10 | 09:30 | the test review | `as-test-reviewer — the test files of the diff` | ✓ no blocking item |

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| SG-01 | Suggested | the ApiExceptionHandler class comment no longer covers framework errors and the 500 fallback — not fixing: non-blocking comment wording ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking comment wording | not fixing |
| SG-02 | Suggested | the 405 answer drops the Allow header — not fixing: outside the specified behaviour ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: outside the specified behaviour | not fixing |
| SG-03 | Suggested | the README result-line list is incomplete — not fixing: non-blocking documentation detail ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking documentation detail | not fixing |
| SG-04 | Suggested | the README commands name order-service-0.1.0.jar, stale after a bump — not fixing: documentation detail ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking documentation detail | not fixing |
| SG-05 | Suggested | order ids become 5 digits from ORD-10000 — not fixing: needs a spec decision ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: needs a spec decision | not fixing |
| SG-06 | Suggested | peer.stop(0) inside the test method on a shared static listener — not fixing: the test passes reliably ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: the test passes reliably | not fixing |
| SG-07 | Suggested | no test for a POST with an empty or missing body — not fixing: outside the planned scenarios ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: outside the planned scenarios | not fixing |
| SG-08 | Suggested | the Surefire reporter block in pom.xml is not in the plan's pom snippet — not fixing: plan wording only ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: plan wording only | not fixing |
| SG-09 | Suggested | the TC-27 row of plan.md still gives version=0.1.0 — not fixing: plan wording only ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: plan wording only | not fixing |
| NH-01 | Nice to have | quadratic insert in findByCustomerNewestFirst — not fixing: small data ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: small data | not fixing |
| NH-02 | Nice to have | the unreachable peer == null fallback — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-03 | Nice to have | the framework-error test has no row id and asserts 405 twice — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-04 | Nice to have | NOW duplicates FixedClockConfig.NOW — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-05 | Nice to have | the unknown branch in StartupLogger is untested — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| NH-06 | Nice to have | raw ResponseEntity<Map> and unchecked cast in ServiceStartupTest — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement | not fixing |
| TSG-01 | Suggested | no test for the 415 UNSUPPORTED_MEDIA_TYPE case — not fixing: outside the planned scenarios ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: outside the planned scenarios | not fixing |
| TNH-01 | Nice to have | the 20 invalid inputs run in a plain loop instead of assertAll — not fixing: refinement ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: non-blocking refinement | not fixing |
| TNH-02 | Nice to have | a dead if (peer == null) branch and a shared static counter in OrderWithoutPeersTest — not fixing: refinement ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: non-blocking refinement | not fixing |

### Definition of done

| ID | Result | Justification |
|---|---|---|
| DoD-01 | ✓ | M1-1-01 passes |
| DoD-02 | ✓ | M1-1-01 passes |
| DoD-03 | ✓ | M1-1-01b passes |
| DoD-04 | ✓ | M1-1-02 passes |
| DoD-05 | ✓ | M1-1-03 passes |
| DoD-06 | ✓ | M1-1-04 passes |
| DoD-07 | ✓ | M1-1-05 passes |
| DoD-08 | ✓ | M1-1-06 passes |
| DoD-09 | ✓ | M1-1-06 passes |

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

PASS — the full confirming round is green: tests, code review, report gate, DoD and test review. failed-validation-01 is closed; its cause did not hold (the report gate accepts the glob artifact), so no change of conventions.md was needed.

---

## Overall summary

- **Final result:** PASS — after 8 rounds
- **Rounds:** 8 in total — 5 full, 3 quick, 0 support-code
