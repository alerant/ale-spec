<!--
  The PROJECT-LANGUAGE blocks of `input-from-prev` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/input-from-prev.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:IP1-tetel-formatum -->
# Cycle NN: <title> — <target phase> input from an earlier phase

- [ ] I01 — [the handed-over information] _(source: 02-write-spec)_
- [x] I02 — [the handed-over information] _(source: 01-add-cycles)_ → incorporated: plan.md "Planned changes"
- [x] I03 — [the handed-over information] _(source: 02-write-spec)_ → rejected: outside the cycle scope (out of scope)
<!-- ANCHOR:IP5-kesobbi-ciklus-formatum -->
### Input from prev cycle

- [ ] [the item] — **why:** <one sentence> _(source: cycle-NN · 03a-write-code-plan · YYYY-MM-DD)_
- [x] [the item] — **why:** <one sentence> _(source: cycle-NN · 07-validate · YYYY-MM-DD)_ → incorporated: spec.md, <section>

## Input for future cycles

- [ ] [the item] — **cycle:** <cycle-MM-name | a new cycle: <topic>> — **why:** <one sentence> _(source: cycle-NN · 06-implement · YYYY-MM-DD)_
- [x] [the item] — **cycle:** a new cycle — **why:** <one sentence> _(source: cycle-NN · 02-write-spec · YYYY-MM-DD)_ → assigned: `cycle-KK-<name>`
<!-- ANCHOR:IP8-kovetkezo-ciklus-formatum -->
# Cycle NN: <title> — input for the next cycle

- [ ] U01 — [the item in one line] _(source: cycle-NN · 03a-write-code-plan · YYYY-MM-DD)_
  [the details: field list, error cases, example request / response, verbatim constraints of the user]
- [x] U02 — [the item in one line] _(source: cycle-NN · 07-validate · YYYY-MM-DD)_ → taken over: cycle-KK-<name>

The roadmap pointer (in the `### Input from prev cycle` subsection or the `## Input for future cycles` section):

- [ ] <the topic in one line> — details: cycle-NN-<name>/spec-input-for-upcoming.md _(source: cycle-NN · 03a-write-code-plan · YYYY-MM-DD)_
- [x] <the topic in one line> — details: cycle-NN-<name>/spec-input-for-upcoming.md _(source: …)_ → taken over: cycle-KK-<name>
