<!--
  The PROJECT-LANGUAGE blocks of `as-reviewer` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/reviewer.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:RV1-code-review-formatum -->
# Code review — cycle-NN-<cycle-name>, round N

**Review state:** in progress | finished
**Round:** N — full round | quick round
**What it reviewed:** the complete diff (`<target>...HEAD`) | the open items of the previous round (`round-NN/code-review.md`) and the diff of the fix

## Summary

_Two or three sentences without codes: what the change does, whether it is in order, and if not, what the most important problem is. For a partial review, state here what you did not look at._

## Items of the previous round

_(only in a quick round)_
- **MF-01** — closed: <what changed that made the problem go away>
- **MF-02** — still open: <why it did not go away> — the item also appears in the `Must fix` section, with the same identifier

## Must fix

- **MF-01** — `<file>:<line>` — <what is wrong, in an understandable sentence, and why it prevents correct operation>
- **MF-02** — `<file>:<line>` — <what is wrong — the code follows the text of the DoD literally, but it is wrong this way> [spec-conflict: DoD-NN]

## Suggested

- **SG-01** — `<file>:<line>` — <the suggested fix and its reason>

## Nice to have

- **NH-01** — `<file>:<line>` — <the refinement>
