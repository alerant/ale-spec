# Fix worklist — cycle-01-core, round 3

**Report:** `../validation-report.md` — round 3
**Fix attempt:** 1/3
**State:** 0 open · 9 done

_The failed items of round 3 that this fix corrects. The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this folder. No fix goes into `tasks.md`._

**Common cause of DoD-01 … DoD-09:** `dod-check.py` joins the evidence ids of `spec.md` (`M1-1-01`, `M1-1-01b`, `M1-1-02` … `M1-1-06`) with the test names in the Surefire JUnit XML. The XML names the tests by method name (`m1_1_01_createReturns201`), but the plan's rule is that the test name is the `@DisplayName`, which starts with the row id (`M1-1-01 a valid order …`). Fix: make Surefire write the display name as the test case name, for example in `pom.xml` configure `maven-surefire-plugin` with `<statelessTestsetReporter implementation="org.apache.maven.plugin.surefire.extensions.junit5.JUnit5Xml30StatelessReporter"><usePhrasedTestCaseMethodName>true</usePhrasedTestCaseMethodName></statelessTestsetReporter>`. Do not change a test assertion, a `DoD`, the plan or the spec. Check that every test whose row id is named as evidence has a `@DisplayName` starting with that row id (add the id to the display name only where it is missing). The `[CHECK]` selectors of `tasks.md` use method names with `-Dtest=`, which this does not affect.

- [x] **DoD-01** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-01` is not found in the XML test names.
      **Where:** `pom.xml`
      **Evidence:** `results.json`, `dod-check.py` output
      **Check:** `mvn -q test -Dgroups=unit` then `python3 .github/scripts/dod-check.py specs/cycle-01-core --round-dir specs/cycle-01-core/test-report/validate/round-03` is not needed; check the XML: `grep -c 'testcase name="M1-1-01' target/surefire-reports/TEST-org.example.tariffchange.order.api.OrderApiTest.xml` after `mvn -q verify -Dgroups=integration`
- [x] **DoD-02** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-01` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-03** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-01b` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-04** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-02` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-05** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-03` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-06** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-04` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-07** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-05` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-08** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-06` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
- [x] **DoD-09** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
      **What is wrong:** evidence `M1-1-06` is not found (same cause).
      **Where:** `pom.xml`
      **Evidence:** `dod-check.py` output
      **Check:** as DoD-01
