<!--
  The PROJECT-LANGUAGE blocks of `synchronize-cycle` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/synchronize-cycle.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters (8.9).
  WARNING: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:zaro-uzenet-a -->
*"The fresh main branch is brought into the cycle branch (<rebase | merge>), the suspension marker is deleted (`<commit>`). Since the branching point, on the main branch changed: <a short summary of the files>. <past the analysis: The plan passed on the old base, so the next step is the re-analysis; on `PASS` the cycle continues where it stood (`<phase>`), on `FAIL` `05` tells which phase fixes it. | during planning: Planning continues with the next phase; the analysis will already run on the fresh base. | in a quick-flow cycle: The quick-flow continues where it stood (`<phase>`); its closing checks already run on the fresh base.> Run a `/clear` command before it:*

Then the output of `phase-close.py`, **verbatim** (the script chooses the command from the phase statuses of the cycle); nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-name>
```

_If the script cannot run, the link before the command:_
*<doc-link:the main-branch sync|full-flow#main-ahead>*
```
</as-analyze input: @specs/<cycle-NN-name> | the command of the next phase | /as-quick-flow input: @specs/<cycle-NN_quick-flow_name>>
```
*"*
<!-- ANCHOR:zaro-uzenet-c -->
*"The main branch was ahead: the fresh main branch is brought into the cycle branch (<rebase | merge>). Since the branching point, on the main branch changed: <a short summary of the files>. <past the analysis: The plan passed on the old base, so the next step is the re-analysis; on `PASS` the cycle continues where it stood (`<phase>`), on `FAIL` `05` tells which phase fixes it. | during planning: Planning continues with the next phase; the analysis will already run on the fresh base. | in a quick-flow cycle: The quick-flow continues where it stood (`<phase>`); its closing checks already run on the fresh base.> Run a `/clear` command before it:*

Then the output of `phase-close.py`, **verbatim** (the script chooses the command from the phase statuses of the cycle); nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-name>
```

_If the script cannot run, the link before the command:_
*<doc-link:the main-branch sync|full-flow#main-ahead>*
```
</as-analyze input: @specs/<cycle-NN-name> | the command of the next phase | /as-quick-flow input: @specs/<cycle-NN_quick-flow_name>>
```
*"*
<!-- ANCHOR:zaro-uzenet-b -->
*"An unincorporated bug report: <`bugfix-XX` — title>. The cycle stands in the `<phase>` phase, the bug report is read by `<02 | 03a>`, so it has to be walked again from there: <the phases in order>. Run the phases with the usual skills: a phase whose document is done reopens its own because of the bug report, and closes it with the usual approval; the incorporating phase writes the status of the bug report as `Incorporated`. The first — `/clear` before it:*

Then the output of `phase-close.py`, **verbatim** (the script chooses the command from the phase statuses of the cycle); nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-name>
```

_If the script cannot run, the link before the command:_
*<doc-link:the bug-fix route|full-flow#bugfix-route>*
```
<the command of the first phase to walk again, e.g. /as-write-spec input: @specs/<cycle-NN-name>>
```
*"*
<!-- ANCHOR:nincs-teendo -->
*"There is nothing to synchronize: the cycle is not suspended, the main branch is not ahead, and all of its bug reports are incorporated. Continue the cycle with the `<next phase>` phase."*
