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

<!-- ANCHOR:kivonat-fejlec -->
# External review — PR #<N> (<spec | plan>)

**<field:f_status>:** <status:er_waiting>
**<field:f_er_pr>:** <the URL of the PR / MR> (#<N>)
**<field:f_er_subject>:** <spec | plan>
**<field:f_er_phase>:** <02 | 03a | 03b>
**<field:f_er_branch>:** `<the cycle branch>--review-<phase>`
**<field:f_er_commit>:** `<the head of the review branch when the PR was opened>`
**<field:f_er_previous>:** <— | `pr-<M>-<spec | plan>.md` (<status:er_rejected>)>

The external review of the draft: the phase does not close until someone other than the author has accepted the PR (merged it, or approved it and it was merged). The rounds of the digest are written by `/as-external-review-process`; the items are incorporated by the phase.
<!-- ANCHOR:kor-blokk -->
## <sec:round> <N> — <YYYY-MM-DD>

**<field:f_er_pr_state>:** <open | open, approved | closed without merging>
**<field:f_er_processed>:** `<identifier>`, `<identifier>`

### <sec:er_digest>

- <who> — <`file:line` | general> — <one sentence: what they object to or ask for> → <`Rnn` | no change: <why, decided with the user>>

### <sec:er_items>

- [ ] R01 — <what to change, decidably> (← <who>)
<!-- ANCHOR:felulbiralas-kerdes -->
*"The PR (#<N>) was merged by its author (<who>), and nobody else approved it — so the review is not accepted, and the phase cannot close. Do you override? If yes: who decides so, and why (it goes into the digest and the phase-closing commit in your words). If not: the way out is a new review round (`/as-external-review-create`)."*
