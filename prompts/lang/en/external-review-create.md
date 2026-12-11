<!--
  The PROJECT-LANGUAGE blocks of `external-review-create`.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/external-review-create.md#<anchor>`.
  The description of the PR is for the reviewer (in the project language); its sentence "approve,
  do not merge" is mandatory — the author's `/as-external-review-process` merges after an approval
  given after the review branch's last commit.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  WARNING: no comment-closing sequence may go into this leading note.
-->

<!-- ANCHOR:pr-cim -->
The title of the PR: `cycle-NN: <spec | plan> review (<02 | 03b>)`.
<!-- ANCHOR:pr-leiras -->
## External review — <spec | the whole plan (code plan + test plan)>, cycle-NN

This PR sends the **draft** of `<spec.md | plan.md>` for review before the phase closes. The target of the PR is the cycle branch (`<the cycle branch>`), the review branch (`<the review branch>`) carries the draft. The document shows **as a new file, whole**: for the review it was taken off the cycle branch, so you look at all of it, not only the latest change.

**What to look at:** <spec: the business behavior, the acceptance criteria (`DoD-NN`) and the test specification | plan: the planned changes, the affected components, the risks and the decisions; the test scenarios, the test data sheets and the machine run table>.

**How to give feedback:** in any form the provider allows — a comment, a question, a review, a line-level remark. The author goes through the comments, decides about each one, and pushes the fix to this branch — then you look again.

**How to accept it:** **approve** the PR after its last commit — do not merge it: the author merges it when every comment is incorporated. A new commit after your approval (an incorporated fix) asks for your approval again.

If the draft cannot be accepted like this, close the PR without merging, and give the reason in a comment.
<!-- ANCHOR:zaro-uzenet -->
*"The external review is open: <the URL of the PR / MR> (#<N>), the review branch `<the review branch>` → the cycle branch `<the cycle branch>`. The result file: `specs/<the cycle folder>/<spec | plan>-pr-result-<N>.md` (Waiting), the status of `<spec.md | plan.md>`: `<status:under_review>`; commit: `<sha>`.*

*For the review there is no `<spec.md | plan.md>` on the cycle branch: it lives on the review branch (that is why the PR shows it whole), and the merge brings it back.*

*From now on the cycle is locked: no other command runs in it until the round closes — only processing the review moves it on (or abandoning the cycle).*

*What comes next:*
- *for the colleague: the link of the PR above — its description tells what to look at, and that they approve, not merge;*
- *when they have commented, asked or approved — <doc-link:`/as-external-review-process`|skills-and-agents#as-external-review-process> —, run `/clear`, then:*

  ```
  /as-external-review-process pr: <N>
  ```

  *It interviews you about the comments, and tells what comes next (incorporating on the review branch, or — after the approval — merging and closing the phase).*
*"*
