<!--
  The PROJECT-LANGUAGE blocks of the external review (PR / MR) result file (`<spec|plan>-pr-result-<N>.md`).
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
# PR review result — PR #<N> (<spec | plan>)

**<field:f_status>:** <status:er_waiting>
**<field:f_er_pr>:** <the URL of the PR / MR> (#<N>)
**<field:f_er_subject>:** <spec | plan>
**<field:f_er_phase>:** <02 | 03b>
**<field:f_er_branch>:** `<the cycle branch>--review-<02 | 03b>`
**<field:f_er_commit>:** `<the head of the review branch when the PR was opened>`
**<field:f_er_previous>:** <— | `<spec | plan>-pr-result-<M>.md` (<status:er_rejected>)>

The external review of the <spec | whole plan>: while it runs, the cycle moves on only through `/as-external-review-process` (the interview about the comments → the rounds below) and the incorporation of the items on the review branch. The round closes when a colleague has approved the PR after the review branch's last commit and every item is incorporated: then `/as-external-review-process` merges the PR and closes the phase.
<!-- ANCHOR:kor-blokk -->
## <sec:round> <N> — <YYYY-MM-DD>

**<field:f_er_pr_state>:** <open | open, approved | closed without merging>
**<field:f_er_processed>:** `<identifier>`, `<identifier>`

### <sec:er_digest>

- <who> — <`file:line` | general> — <one sentence: what they object to or ask for> → <`Rnn` | no change: <why, decided with the user>>

### <sec:er_items>

- [ ] R01 — <what to change, decidably> (← <who>)
<!-- ANCHOR:felulbiralas-kerdes -->
*"The PR (#<N>) was merged by its author (<who>), and nobody else approved it — so the review is not accepted, and the phase cannot close. Do you override? If yes: who decides so, and why (it goes into the result file and the phase-closing commit in your words). If not: the way out is a new review round (`/as-external-review-create`)."*
