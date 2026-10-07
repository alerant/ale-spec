<!--
  The PROJECT-LANGUAGE blocks of `validate-quick-flow`.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/validate-quick-flow.md#<anchor>`.
  The stopping message and the failure description template are shared with `07`:
  they live in the anchors of `lang/07-validate.md`.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:zaro-uzenet -->
5. Report: *"Validation succeeded, the status of `tasks.md` is `<status:done>`. We can continue with the end of the cycle, according to the `## <sec:cv_review_and_merge>` section of `conventions.md` (`PR submission: no` → the merge on your machine, `yes` → a pull request). Before the new step, be sure to run a `/clear` command to empty the context, then use the matching command:*
   > ```
   > /as-merge-deploy-test input: @specs/cycle-NN_quick-flow_<cycle-name>
   > /as-create-pr input: @specs/cycle-NN_quick-flow_<cycle-name>
   > ```
   > *<doc-link:`/as-merge-deploy-test`|skills-and-agents#as-merge-deploy-test> · <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>*
   *<if a listed category had a skipped test: which one, and what remained unproven that way>"*
