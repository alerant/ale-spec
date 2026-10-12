<!--
  The PROJECT-LANGUAGE block of the common question form (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/questions.md#<anchor>`. Every question register (the open questions of
  the roadmap, `spec-questions.md`, `plan-questions.md`, `tasks-questions.md`,
  `doc-sync-questions.md`) uses this list; the heading comes from the phase.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:questions-struktura -->
_As an answer the number and the letter are enough; `ok` = the proposal, `all ok` = the proposal for every open question._

- [ ] Q01 — <full question sentence>? — Why it matters: <one sentence> · (a) … · (b) … · proposal: (a), because …
- [x] Q02 — <full question sentence>? — Why it matters: <one sentence> · (a) … · (b) … · proposal: (a), because … → <decision / short answer>
- [ ] Q03 — <full question sentence>? — Why it matters: <one sentence> · (a) … · (b) … · proposal: (b), because … _(raised by Q02)_
