<!--
  The PROJECT-LANGUAGE blocks of `small-change`.
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/small-change.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  Every anchor is a SINGLE paragraph, so it can be inlined within a line too.
  WARNING: no comment-closing sequence may go into this leading note.
-->

<!-- ANCHOR:figyelmeztetes -->
*"⚠ This change goes outside a cycle: without a spec, a plan and a code review, only with fast tests and static checks. It is meant for a POC and a quick intervention; for production code `/as-quick-flow` or a full cycle (`/as-add-cycles`) is recommended."*
<!-- ANCHOR:no-vcs -->
*"In a project without version control the small-change path has no branch and no commit, so it does not start here. For a small task: `/as-quick-flow input: <the description>`."*
<!-- ANCHOR:futo-ciklus -->
*"You stand on the branch of a cycle (`<branch>`): inside a cycle the route of the cycle applies (the next phase, or for a bug `/as-report-bug`). The small-change path starts from the main branch, with a clean working tree — switch over (`git switch <main branch>`), and call it again."*
<!-- ANCHOR:elutasitas -->
*"⚠ This is not a small change that leaves behavior untouched (<one sentence: why — it affects behavior / a new feature / several components / it would need a test>), so the small-change path does not start it. For a small, bounded task: `/as-quick-flow input: <the description>`; for a bigger one, with more steps: `/as-add-cycles`."*
<!-- ANCHOR:megallas -->
*"STOP: <what failed: the fast test / the static check — the gist of the output>. No commit, the change stayed in the working tree. The recommended route: <by the level of the size guard: `/as-quick-flow input: <the description>` | `/as-add-cycles`>."*
<!-- ANCHOR:jovahagyas-kerdes -->
*"⚠ A change outside a cycle — for a POC and a quick intervention; production code belongs to `/as-quick-flow` or a full cycle. **The change:** <the summary of the diff: files, the essential lines>. **Why it does not affect behavior:** <one sentence>. **Checks:** fast tests <green | did not run: <reason>>, static check <green | no `implement` row>. **Merge:** <without a PR: fast-forward onto `<main branch>`, without a push | with a PR: the closing message gives the push and the PR-opening command>. **Version:** <no bump | PATCH, as you asked>. Do you approve it this way?"*
