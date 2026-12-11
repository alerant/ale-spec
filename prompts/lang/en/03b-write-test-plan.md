<!--
  The PROJECT-LANGUAGE blocks of `03b-write-test-plan` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/03b-write-test-plan.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:statusz-megerosites -->
*"The test plan quality check passed and every question is closed. Is the plan ready for writing tasks? If you confirm, I will switch it to `<status:ready_for_tasks>` status."*

<!-- ANCHOR:zaro-uzenet -->
**The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

> *"The plan is done. We can continue with step 4 (tasks)."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03b --cycle specs/cycle-NN-<cycle-name>
```

_If the script cannot run, the tail by hand, in the same order:_
> `Commit: <identifier> — <message>`
> <doc-link:`/as-write-tasks`|skills-and-agents#as-write-tasks>
> *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
> ```
> /as-write-tasks input: @specs/cycle-NN-<cycle-name>/plan.md
> ```

**If you closed a sent-back item** (`plan-input-from-next.md`, NX5): the phase's own sentence names the closed item and the sender; you call `phase-commit.py` with `--no-close` — the tail of the script would give the command of the next phase, but after a send-back the sender continues —, and you give the tail by hand, in the same order, with the command of the sender:

> *"The plan is done; I closed the sent-back item `Nnn` (source: `<04>`). The sender continues."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03b --cycle specs/cycle-NN-<cycle-name> --no-close
```

> `Commit: <identifier> — <message>`
> <doc-link:`/as-write-tasks`|skills-and-agents#as-write-tasks>
> *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use the command of the sender:*
> ```
> /as-write-tasks input: @specs/cycle-NN-<cycle-name>/plan.md
> ```

**If you sent back** (`spec-input-from-next.md / plan-input-from-next.md`, NX3): there is no phase-closing commit and no tail — the phase has not closed. Your message is the notice of the send-back (the file, the identifier, the why, the command of the target phase, NX3); nothing after it.
