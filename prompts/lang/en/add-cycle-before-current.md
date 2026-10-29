<!--
  The PROJECT-LANGUAGE blocks of `add-cycle-before-current` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/add-cycle-before-current.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters (8.9).
  WARNING: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:design-input-sablon -->
# cycle NN design input from user

**<field:f_suspended_cycle>:** <cycle-NN-name> · `<the running cycle's branch>` branch · <the phase where it stopped>

> **Priority cycle.** It was inserted before the running cycle (`/as-add-cycle-before-current`): the running cycle
> moved back by one, and waits suspended until this cycle is merged. The cycle end reads the field above (where to
> return) — do not rewrite it.
>
> The task goes here: expectations, a sketch of the behavior, constraints, references. `as-write-spec` (02) reads
> the behavioral, `as-write-code-plan` (03a) the technical content from it; in the quick flow it is the input of
> `as-quick-flow`.

<The description of the task — the user's words, or the content of the brainstorm work file.>

<!-- ANCHOR:zaro-uzenet -->
*"The running cycle (`<cycle-NN-name>`) moved back by one (`<cycle-NN+1-name>`, branch `<…>`) and waits suspended; <the other shifted cycles, if any>. The priority cycle has started: `specs/<cycle-NN_priority_…>/`, branch `<feature/…>`. The next step — run a `/clear` command first:*

Then the output of `phase-commit.py` (this call commits too, according to the *Phase-closing commit*), **verbatim**; nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase add-cycle-before-current --cycle specs/<cycle-NN_priority_…>
```

_If the script cannot be run, the link before the command:_
*<doc-link:inserting a cycle before|full-flow#priority-cycle>*
```
<full flow: /as-write-spec input: @specs/<cycle-NN_priority_slug> | quick-flow: /as-quick-flow input: @specs/<cycle-NN_priority_quick-flow_slug>/cycle-design-input.md>
```
*After the priority cycle is merged, the closing message of the cycle end leads back into the suspended cycle (`/as-synchronize-cycle`)."*
