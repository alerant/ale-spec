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
5. Report:
   **The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

   > *"Validation succeeded, the status of `tasks.md` is `<status:done>`. We can continue with the end of the cycle, according to the `## <sec:cv_review_and_merge>` section of `conventions.md` (`PR submission: no` → the merge on your machine, `yes` → a pull request). <if a listed category had a skipped test: which one, and what remained unproven that way>"*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase validate-quick-flow --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<the commit message per the commit format of conventions.md>"
   ```

   _If the script cannot run, the tail by hand, in the same order:_
   > `Commit: <identifier> — <message>`
   > <according to the `PR submission` field: `no` and `n/a` (without version control) → <doc-link:`/as-merge-deploy-test`|skills-and-agents#as-merge-deploy-test> · `yes` → <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>>
   > *Before the new step, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > <ONE command according to the `PR submission` field:>
   > <no, n/a: /as-merge-deploy-test input: @specs/cycle-NN_quick-flow_<cycle-name> | yes: /as-create-pr input: @specs/cycle-NN_quick-flow_<cycle-name>>
   > ```
