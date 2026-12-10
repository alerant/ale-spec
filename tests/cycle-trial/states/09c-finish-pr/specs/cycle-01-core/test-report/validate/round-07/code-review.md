# Code review — cycle-01-core, round 7

**Review state:** finished
**Round:** 7 — quick round
**What it reviewed:** the open items of the previous round (`round-06/code-review.md`) and the diff of the fix (`round-07/review-input/review.diff`, 1 file)

## Summary

The fix replaces the hard-coded `0.1.0` in the startup-line assertion of `ServiceStartupTest.java` with the content of the `VERSION` file, the same way the health/info test already reads it, so the test follows the version bump of the PR path. The only open Must fix of round 6 (MF-01) is closed, and the fix adds no new code problem: the imports it needs are already in the file and the assertion is still a real check on the captured output. The only item left is a documentation trace of the same literal in the plan's TC-27 row, raised as a Suggested item.

## Items of the previous round

- **MF-01** — closed: `ServiceStartupTest.m1_1_01_jsonLogsWithoutBanner` now builds the expected line from `Files.readString(Path.of("VERSION")).trim()` instead of the literal `version=0.1.0`, so the assertion follows the `VERSION` file after the bump.

The other open items of round 6 (SG-01..08, NH-01..05) are not touched by the fix diff and are not re-listed; they remain as recorded in round 6.

## Must fix

None.

## Suggested

- **SG-09** — `specs/cycle-01-core/plan.md:1211` — The plan's TC-27 row still states the expected startup line with the literal `version=0.1.0` (the same literal stands in the verification step at `plan.md:1220`), while the test now compares with the `VERSION` content. After the next bump the plan would describe a line the test no longer expects. Write the expected value as `version=<VERSION>` (the `VERSION` file's content) in the TC-27 row and in the line of the `Expected` column, as the TC-26 row already does for the build version. Documentation only; the code is correct.

## Nice to have

None.
