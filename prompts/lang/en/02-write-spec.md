<!--
  The PROJECT-LANGUAGE blocks of `02-write-spec` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/02-write-spec.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:spec-questions-cim -->
# Cycle NN: <title> — Spec questions

<!-- ANCHOR:statusz-megerosites -->
*"The spec quality check passed and every question is closed. Is the spec ready for planning? If you confirm, I will switch it to `Ready for planning` status."*

<!-- ANCHOR:zaro-uzenet -->
**The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

> *"The spec is done. We can continue with step 3 (plan)."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 02 --cycle specs/cycle-NN-<cycle-name>
```

_If the script cannot run, the tail by hand, in the same order:_
> `Commit: <identifier> — <message>`
> <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan>
> *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
> ```
> /as-write-code-plan input: @specs/cycle-NN-<cycle-name>/spec.md, cycle: cycle-NN-<cycle-name>
> ```

**If you closed a sent-back item** (`spec-input-from-next.md`, NX5): the phase's own sentence names the closed item and the sender; you call `phase-commit.py` with `--no-close` — the tail of the script would give the command of the next phase, but after a send-back the sender continues —, and you give the tail by hand, in the same order, with the command of the sender:

> *"The spec is done; I closed the sent-back item `Nnn` (source: `<03a | 03b>`). The sender continues."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 02 --cycle specs/cycle-NN-<cycle-name> --no-close
```

> `Commit: <identifier> — <message>`
> <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> — the sender's
> *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use the command of the sender (of the two, the one by the `source` field of the item):*
> ```
> /as-write-code-plan input: @specs/cycle-NN-<cycle-name>
> /as-write-test-plan input: @specs/cycle-NN-<cycle-name>
> ```
