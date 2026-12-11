<!--
  The PROJECT-LANGUAGE blocks of `external-review-process`.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/external-review-process.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  WARNING: no comment-closing sequence may go into this leading note.
-->

<!-- ANCHOR:dontes-kerdes -->
*"<who> wrote about <`file:line` | the whole PR>: <a one-sentence digest>. Why it matters: <one sentence — what it touches in the draft>. Options: (a) we change it — <how, in one sentence>; (b) we do not change it — <why that may be right too>. My recommendation: <a | b>, because <one sentence>. Which one?"*
<!-- ANCHOR:zaro-uzenet -->
*<After the interview, with an open PR:> "The round is ready: `<the result file>` — `## Round <N>`, <k> comments, <t> items (<Rnn, …>), the state `<status:er_changes_requested>`; commit: `<sha>`, pushed to the review branch (`<the review branch>`). The cycle stays locked. Next the items are incorporated on the review branch — the subject's phase: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> (spec) · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> (plan; an item about the code plan: <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan>). It pushes the fix into the same PR; then the colleague looks again, and when they have commented or approved, `/as-external-review-process pr: <N>` again. Run `/clear`, then:*

```
</as-write-spec cycle-NN-<name> | /as-write-test-plan input: @specs/cycle-NN-<name>>
```
*"*

*<After the close:> the closing message of `phase-close.py` (the phase is closed, the next command) — verbatim, after one sentence: "PR #<N> is merged (accepted by <who>), the result file is `<status:er_accepted>`, the review branch is deleted; the <spec | plan> is `<status:ready_for_plan | ready_for_tasks>`."*

*<After the rejection:> "PR #<N> was closed without merging: the review is rejected. You are on the cycle branch (`<the cycle branch>`), the draft and the result file are committed there (`<sha>`), the status of `<spec.md | plan.md>` is `<status:draft>`, the review branch is deleted. Next the items (<Rnn, …>) are incorporated on the cycle branch — then the phase's usual closing question comes (done, or a new external review). Run `/clear`, then:*

```
</as-write-spec cycle-NN-<name> | /as-write-test-plan input: @specs/cycle-NN-<name>>
```
*"*
