<!--
  The PROJECT-LANGUAGE blocks of the `as-test-reviewer` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the form of the marker
  is `lang/test-reviewer.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase them, do not unify them.
  The ANCHOR lines are NOT part of the inlined text, they are only delimiters (8.9).
  WARNING: no comment-closing sequence may get into this leading note.
-->

<!-- ANCHOR:test-review-formatum -->
# The test review — cycle-NN-<cycle-name>, round N

**Review state:** in progress | finished
**Round:** N — full round
**What it reviewed:** the tests of the cycle (`<target>...HEAD`, the test files) — according to `test-conventions.md`, `spec.md` and `plan.md`

## Summary

_Two or three sentences without codes: do the tests check what the spec and the plan expect, and if not, what is the most important gap. If a comparison was left out (for example there is no `test-conventions.md`), say it here._

## Coverage

| Against | Test | Verdict |
|---|---|---|
| DoD-01 | `<file> > <test name>` | ✓ it checks the behaviour |
| TS-02 | — | ✗ there is no test for it — see TMF-01 |

## Must fix

- **TMF-01** — `<file>:<line>` — <what is wrong, in an understandable sentence, and why the test does not check the behaviour> — measure: `TS-02`

## Suggested

- **TSG-01** — `<file>:<line>` — <the suggested fix and its reason> — measure: <`DoD-NN` / `TS-NN` / the expectation of `test-conventions.md`>

## Nice to have

- **TNH-01** — `<file>:<line>` — <the refinement>
