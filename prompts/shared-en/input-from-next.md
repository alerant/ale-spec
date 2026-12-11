<!--
  SHARED rule on SENDING BACK (`*-input-from-next.md`) — NX1–NX5.
  This is NOT a standalone skill/agent but a shared text block that the installer
  (install-helper.py) inlines at build time into the installed version of the referencing skill
  (an INCLUDE marker in `04`, an INCLUDE-ON-DEMAND marker in `02`, `03a`, `03b`).
  Referenced by: 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks.
  Its pair is `input-from-prev.md` (carries forward); this one carries back. The machine guard:
  analyze-gate-check.py (NX4) and cycle-status.py. It has no frontmatter: its content is copied
  verbatim. Edit it here.
-->
### Sending back to an earlier planning phase (`*-input-from-next.md`) — NX1–NX5

**NX1 — the channel and its scope.** If a later planning phase finds a gap in the closed document of an earlier phase, one without which its own work cannot be done and which it does not fill itself, it writes the reason for the gap into a hand-over file, in the folder of the cycle:

| File | Who writes it | Who consumes it |
|---|---|---|
| `spec-input-from-next.md` | `03a`, `03b` | `02` |
| `plan-input-from-next.md` | `03b` (for the code half), `04` (for either half) | `03a` or `03b`, by the `target phase` field of the item |

**The threshold — what goes back, and what does not.** Only a gap without which your phase cannot work goes back: the file or the section is missing, there is no acceptance condition, or a choice has to be made between two different behaviours. A contradicting sentence and an execution detail you decide yourself, **as an assumption**: a closed question in your own `*-questions.md` (`[x] Knn … → assumption: <the decision, with a one-sentence reason>`), and the analysis of `05` checks it. In a training installation there is no sending back: there the phase always decides itself (by the training rule).

The channel lives only in the planning stage, until `05` closes — after that a change of the approved document is a drift. The file is created only with an item, and the item is written **only by `input-from-next.py`** (NX3) — the gate stops on a hand-written item. An item is not deleted: on closing it gets `[x]` and `→ incorporated: <where>` or `→ rejected: <why>`. The boundary: `*-input-from-prev.md` carries forward ("I know it, but it does not belong here"), this channel carries back ("it is missing, and it is not mine to fill"). If the user can decide it with one answer, that is not a send-back but a question of your own phase.

**NX2 — the form of an item.** One item is one gap: the source (the sending phase and the date), the target phase, what is missing (as a list, one per line), the references (`DoD-NN`, `TS-NN`, `[P-…]`, `Qnn`, the output of the gate verbatim), and what the sender waits for. The identifier is the next free `Nnn` in the file:

```md
<!-- INCLUDE:lang/input-from-next.md#NX2-tetel-formatum -->
```

**NX3 — the sender: hands everything over at once, tells, gives the command, stops.**

1. **Everything at once.** It first goes through its whole input, and hands every gap (above the threshold, NX1) over in **one** call — one batch. It writes the items into a JSON file (one object per gap: `missing` — the list of gaps, `refs` — the references, `waits` — what it waits for), and the script writes them at the end of the target file, with a machine line:

   ```bash
   python3 <platform-scripts-mappa>/input-from-next.py add --cycle specs/cycle-NN-<cycle-name> \
     --from <03a|03b|04> --to <02|03a|03b> --items-file <the JSON file>
   ```

   You do **not** write the item into the file by hand. **The limit:** per sender → target pair at most two batches, and a new batch only after the previous one is closed. If the script gives `exit 1`, you do not retry: you follow the printed way out — you decide with an assumption (a closed question in your own `*-questions.md`), or ask the user one question with a recommendation.
2. It tells the user into which file (with a clickable path), with which identifier it wrote, and why.
3. It gives a command to copy for the target phase, in its current argument form — the target phase finds the item on its own (NX5).
4. It stops. It does not commit its own half-done document, and does not rewrite its status; it does not touch the document of the target phase — not even its status. The item and the half-done work stay in the working tree; the phase-closing commit of the target phase carries them (the exception of the working-tree check at the start of a phase).

The message:

<!-- INCLUDE:lang/input-from-next.md#NX3-uzenet -->

**NX4 — an open item blocks.** While an item is open `[ ]`, the gate after the target phase stops on it: the `NX4` finding of `analyze-gate-check.py` (`--plan-code-only` for an item to `02` and `03a`; `--plan-only` and the full mode for every one). If your entry gate fails because of such an item, you do not write a new item: you send the user to the `target phase` of the item, with the identifier and the command of the target phase.

**NX5 — the receiver: reopens, works in, closes, sends back.** An open item addressed to you is an open input (by the reopening rule): you reopen your document, work the gap in, and close the item with the script **before running your own closing gate** — `input-from-next.py close --cycle <folder> --id Nnn --note "<where>"` (`→ incorporated: <where>`), or with a reason and the approval of the user `--rejected --note "<why>"` (`→ rejected: <why>`). The closed item goes through in your phase-closing commit. Your closing message names the sender, and gives its command as the next step (from the `source` field of the item). If while working it in you also find a gap in an even earlier phase, you send it on the same way (NX3). The sender, when run again, checks its own open items at its entry, before the entry gate: if one is still open, it gives the command of the target phase again, and stops.
