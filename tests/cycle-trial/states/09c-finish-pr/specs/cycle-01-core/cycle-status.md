# CYCLE STATUS — cycle-01-core

> A generated file — written from the evidence by `cycle-status.py --write`. Do not edit it by hand: it is a rendering, not a source; no gate ever reads it.

**Description:** Cycle 01: core
**Type:** Full (00-09) flow
**Version:** 0.1.0
**Status:** IN PROGRESS

## Result

_Generated from the evidence after the PASS of the validation — the details are in the linked files._

**Validation:** PASS — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) (round 8)
**The gate of the spec:** `analyze-gate-check --paths-only, --temp-only — PASS (2026-12-10)`
**Merge:** ✓ the cycle branch is merged

### Definition of done

| ID | Result | Evidence |
|---|---|---|
| DoD-01 | ✓ | M1-1-01 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-02 | ✓ | M1-1-01 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-03 | ✓ | M1-1-01b passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-04 | ✓ | M1-1-02 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-05 | ✓ | M1-1-03 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-06 | ✓ | M1-1-04 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-07 | ✓ | M1-1-05 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-08 | ✓ | M1-1-06 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |
| DoD-09 | ✓ | M1-1-06 passes — [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) |

### Items left open

- `SG-01` (Suggested) — the ApiExceptionHandler class comment no longer covers framework errors and the 500 fallback — not fixing: non-blocking comment wording ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking comment wording
- `SG-02` (Suggested) — the 405 answer drops the Allow header — not fixing: outside the specified behaviour ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: outside the specified behaviour
- `SG-03` (Suggested) — the README result-line list is incomplete — not fixing: non-blocking documentation detail ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking documentation detail
- `SG-04` (Suggested) — the README commands name order-service-0.1.0.jar, stale after a bump — not fixing: documentation detail ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking documentation detail
- `SG-05` (Suggested) — order ids become 5 digits from ORD-10000 — not fixing: needs a spec decision ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: needs a spec decision
- `SG-06` (Suggested) — peer.stop(0) inside the test method on a shared static listener — not fixing: the test passes reliably ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: the test passes reliably
- `SG-07` (Suggested) — no test for a POST with an empty or missing body — not fixing: outside the planned scenarios ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: outside the planned scenarios
- `SG-08` (Suggested) — the Surefire reporter block in pom.xml is not in the plan's pom snippet — not fixing: plan wording only ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: plan wording only
- `SG-09` (Suggested) — the TC-27 row of plan.md still gives version=0.1.0 — not fixing: plan wording only ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: plan wording only
- `NH-01` (Nice to have) — quadratic insert in findByCustomerNewestFirst — not fixing: small data ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: small data
- `NH-02` (Nice to have) — the unreachable peer == null fallback — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement
- `NH-03` (Nice to have) — the framework-error test has no row id and asserts 405 twice — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement
- `NH-04` (Nice to have) — NOW duplicates FixedClockConfig.NOW — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement
- `NH-05` (Nice to have) — the unknown branch in StartupLogger is untested — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement
- `NH-06` (Nice to have) — raw ResponseEntity<Map> and unchecked cast in ServiceStartupTest — not fixing: refinement ([review](round-08/code-review.md)) ([review](round-08/code-review.md)) — not fixing: non-blocking refinement
- `TSG-01` (Suggested) — no test for the 415 UNSUPPORTED_MEDIA_TYPE case — not fixing: outside the planned scenarios ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: outside the planned scenarios
- `TNH-01` (Nice to have) — the 20 invalid inputs run in a plain loop instead of assertAll — not fixing: refinement ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: non-blocking refinement
- `TNH-02` (Nice to have) — a dead if (peer == null) branch and a shared static counter in OrderWithoutPeersTest — not fixing: refinement ([test review](round-08/test-review.md)) ([test-review](round-08/test-review.md)) — not fixing: non-blocking refinement

**Open these three files:** [`spec.md`](spec.md) — what was asked · [`test-report/validate/validation-report.md`](test-report/validate/validation-report.md) — what proves it · [`test-report/validate/round-08/code-review.md`](test-report/validate/round-08/code-review.md) — what was reviewed

| Phase | Status | Evidence |
|---|---|---|
| Specification (spec.md) | DONE | `spec.md` |
| Code plan (plan.md) | DONE | `plan.md` |
| Test plan (plan.md) | DONE | `plan.md` |
| Task list (tasks.md) | DONE | `tasks.md` |
| Consistency (analyze-report.md) | DONE | `analyze/analyze-report.md` |
| Implementation (writing code) | DONE | `tasks.md` |
| Validation + review (test-report) | DONE | `test-report/validate/validation-report.md` |
| Documentation (doc-sync-plan.md) | DONE | `doc-sync-plan.md` |
| Merge | DONE | `specs/roadmap.md` |
| PR validation (the PR round) | NOT RUN YET | `test-report/pr-validate/validation-report.md` |
| Manual test plan (not a phase) | NOT RUN YET | `manual-test-plan.md` |

## What is left

- PR validation (the PR round)
