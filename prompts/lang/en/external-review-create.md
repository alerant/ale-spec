<!--
  The PROJECT-LANGUAGE blocks of `external-review-create`.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/external-review-create.md#<anchor>`.
  The description of the PR is for the reviewer (in the project language); its sentence "the
  author does not merge it" is mandatory — the framework's acceptance rule asks for a merger or
  an approver other than the author.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  WARNING: no comment-closing sequence may go into this leading note.
-->

<!-- ANCHOR:pr-cim -->
The title of the PR: `cycle-NN: <spec | plan> review (<02 | 03a | 03b>)`.
<!-- ANCHOR:pr-leiras -->
## External review — <spec | code plan | test plan>, cycle-NN

This PR sends the **draft** of `<spec.md | plan.md>` for review before the phase closes. The target of the PR is the cycle branch (`<the cycle branch>`), the review branch (`<the review branch>`) carries the draft.

**What to look at:** <spec: the business behavior, the acceptance criteria (`DoD-NN`) and the test specification | code plan: the planned changes, the affected components, the risks and the decisions | test plan: the test scenarios, the test data sheets and the machine run table>.

**How to give feedback:** in a comment or a review (a change-requesting review, a line-level remark). The author makes a digest of the comments, decides what to change, and pushes the fix to this branch — then you look again.

**How to accept it:** approve, and merge the PR into the cycle branch. **The author does not merge their own review PR:** the acceptance is valid when someone other than the author merges or approves it — until then the phase does not close.

If the draft cannot be accepted like this, close the PR without merging, and give the reason in a comment.
<!-- ANCHOR:zaro-uzenet -->
*"The external review is open: <the URL of the PR / MR> (#<N>), the review branch `<the review branch>` → the cycle branch `<the cycle branch>`. The digest file: `specs/<the cycle folder>/external-review/pr-<N>-<spec | plan>.md` (Waiting), commit: `<sha>`. **The phase does not close until someone else has accepted the PR** (approves it and merges it into the cycle branch) — do not merge your own review PR.*

*What comes next:*
- *for the reviewer: the link of the PR above — its description tells what to look at and how to accept it;*
- *after feedback (a comment, a change-requesting review, a closing) — <doc-link:`/as-external-review-process`|skills-and-agents#as-external-review-process> —, run `/clear`, then:*

  ```
  /as-external-review-process pr: <N>
  ```

- *after acceptance the closing of the phase — the phase's one of <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> —, `/clear`, then:*

  ```
  </as-write-spec cycle-NN-<name> | /as-write-code-plan input: @specs/cycle-NN-<name> | /as-write-test-plan input: @specs/cycle-NN-<name>>
  ```
*"*
