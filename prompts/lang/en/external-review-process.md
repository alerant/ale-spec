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
*"The digest of the review is ready: `<the digest file>` — `## Round <N>`, <k> pieces of feedback, <t> items (<Rnn, …>), the state `<Changes requested | Rejected | unchanged>`; commit: `<sha>`, pushed to the review branch (`<the review branch>`).*

*<With an open item:> The phase incorporates the items on the review branch, then pushes the fix to the same PR — the phase's one of <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan>. Run `/clear`, then:*

```
</as-write-spec cycle-NN-<name> | /as-write-code-plan input: @specs/cycle-NN-<name> | /as-write-test-plan input: @specs/cycle-NN-<name>>
```

*<Without an item, with an open PR:> There is nothing to change: the PR (<URL>) waits for the reviewer; after new feedback again `/as-external-review-process pr: <N>`, after acceptance the command of the phase (above).*

*<With a merged PR:> The PR is merged — I did not touch the digest: the phase records the acceptance on the cycle branch, and closes there. `/clear`, then the command of the phase (above).*

*<With a rejected review, without an item:> The review is rejected. A new PR from the same review branch: <doc-link:`/as-external-review-create`|skills-and-agents#as-external-review-create> → `/as-external-review-create`; or abandoning the cycle: `/as-add-cycles abandon: NN`."*
