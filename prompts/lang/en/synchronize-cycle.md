<!--
  The PROJECT-LANGUAGE blocks of `synchronize-cycle` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/synchronize-cycle.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters (8.9).
  WARNING: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:zaro-uzenet-a -->
*"The fresh main branch is brought into the cycle branch (<rebase | merge>), the suspension marker is deleted (`<commit>`). Since the branching point, on the main branch changed: <a short summary of the files>. The plan was made on the old base, so the next step is revalidation — run a `/clear` command before it:*
```
/as-analyze input: @specs/<cycle-NN-name>
```
*On `PASS` the cycle continues where it stood (`<phase>`); on `FAIL` `05` tells which phase (`03`/`04`, if needed `02`) fixes it."*
<!-- ANCHOR:zaro-uzenet-b -->
*"An unincorporated bug report: <`bugfix-XX` — title>. The cycle stands in the `<phase>` phase, the bug report is read by `<02 | 03a>`, so it has to be walked again from there: <the phases in order>. Run the phases with the usual skills, with the usual approvals; the incorporating phase writes the status of the bug report as `Incorporated`. The first — `/clear` before it:*
```
<the command of the first phase to walk again, e.g. /as-write-spec input: @specs/<cycle-NN-name>>
```
*"*
<!-- ANCHOR:nincs-teendo -->
*"There is nothing to synchronize: the cycle is not suspended, and all of its bug reports are incorporated. Continue the cycle with the `<next phase>` phase."*
