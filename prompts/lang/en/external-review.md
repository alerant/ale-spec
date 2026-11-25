<!--
  The PROJECT-LANGUAGE blocks of the external review (PR / MR) digest file.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/external-review.md#<anchor>`.
  The header fields and the items are read by `external-review-check.py`: the field names,
  the state values and the `## Round N` heading come from `status-keys.json` — do not rewrite
  them into free text.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  WARNING: no comment-closing sequence may go into this leading note.
-->

<!-- ANCHOR:felulbiralas-kerdes -->
*"The PR (#<N>) was merged by its author (<who>), and nobody else approved it — so the review is not accepted, and the phase cannot close. Do you override? If yes: who decides so, and why (it goes into the digest and the phase-closing commit in your words). If not: the way out is a new review round (`/as-external-review-create`)."*
