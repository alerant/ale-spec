# Failed validation 01 — cycle-01-core

**Status:** Closed
**Closed by:** `test-report/validate/round-08/` — 2026-12-10 09:31
**Check:** the validation on the developer's machine (`test-report/validate/`)
**Evidence:** `test-report/validate/round-05/`
**Suggested phase:** none — a project configuration deficiency, a human decides
**Root cause:** `verified`
**How it was checked:** `.github/scripts/report-gate-check.py:441-455` (`check_artifact` calls `target.exists()` on the literal path, with no glob expansion); the gate output printed `MISSING: …/round-05/target/surefire-reports/*.xml` even after the Surefire XML files were placed at `round-05/target/surefire-reports/TEST-*.xml` from a fresh run
**Predecessor:** —
**The cause of the prior one in this failure:** —
**Created:** 2026-12-10 09:01

## What failed

Round 5, the full confirming round, is green on everything except the test report gate. Fast tests: 32 unit and 12 integration tests passed. Code review: the only `Must fix` (`MF-10`, a claim that `spotless:check` fails) is a false positive — `mvn -q spotless:check` exits 0. The Definition of done: DoD-01 … DoD-09 are all proven (DoD-10 is outside the cycle).

The report gate (`report-gate-check.py … --report-subdir test-report/validate/round-05`) reports both rows of the `## Test reporting` table of `conventions.md` as missing. Both rows name the artifact `target/surefire-reports/*.xml`, relative to the round folder. The gate treats the cell as a literal file or folder path, so a glob can never match. The same gate also failed in round 3.

## Why the fix loop stopped

This is a non-fixable case: the error is in the project configuration (`conventions.md`, owned by `/as-project-setup`), which the validation may not rewrite, and the report command cannot be made to produce a file named `*.xml`. No fix attempt on the code can change the result. The report was produced again with the two report commands of the table and the XML files were placed at the table path (second attempt) — the gate still failed.

## What the loop tried, and why it did not succeed

1. Round 3: the gate looked for `round-03/target/surefire-reports/*.xml`, while `run-tests.py` writes the XML to `round-03/unit/` and `round-03/integration/`; the DoD join was also broken (the Surefire XML used method names). Fix 1 changed the Surefire reporter in `pom.xml` (phrased test case names), which fixed the DoD join.
2. Round 5: the two report commands were run again with the reports directory pointing into the round folder, then the fresh XML files were placed at `round-05/target/surefire-reports/`; the gate still reports them as missing because of the glob in the artifact cell.

## Which phase the failure may be in, and why

None of the cycle phases. The Test reporting table of the project convention is wrong: the artifact cell should name a file or a folder (for example `target/surefire-reports/`, or a path where the run puts the XML). Only the user, through `/as-project-setup`, may change it.

## How to continue

First change the convention, after the phase is closed, with `/clear` or in a new session:

```
/as-project-setup test-report the artifact column of the unit and integration rows must be a folder path that the gate can resolve, for example target/surefire-reports/ (no glob), and the report commands must put the Surefire XML into the round folder
```

Then re-run the validation:

```
/as-validate input: @specs/cycle-01-core/test-report/validate/failed-validation-01.md
```

The code, the tests and the DoD need no change: round 5 shows them green. `MF-10` is a false positive (`mvn -q spotless:check` exits 0), and `SG-07`, `SG-08`, `SG-10` … `SG-12`, `NH-08`, `NH-10` … `NH-12` were consciously not fixed (non-blocking).

## Incorporation and closing

The user changes the convention with `/as-project-setup`; the next green full round of `/as-validate` closes this description. If a failure comes again, this description stays and a new one refers to it.
