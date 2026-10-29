<!-- Source note: REOPENING a done document when an open input exists — a shared
     rule for the `02`, `03a`, `03b`, `04` and `06` phases. Included at the end of the
     phase's entry section. The `bugfix-input.md` (the bug report as input) builds on
     it: that tells WHAT the phase carries over from the input, this one tells WHEN it
     reopens its already done document. A content change to the approved spec and plan
     is not a reopening but a drift (RO5, `drift.md`). Without an input the current stop rule
     of the phase is unchanged.
     Edit it in one place. -->
### If your document is already done: reopening on an open input (RO1–RO5)

On a rerun your own document may already stand on a closed status. Then you **do not stop right away**: first look at whether an open input waits in the cycle. If yes, you reopen your document, incorporate the input, and close it the usual way. If not, the current stop rule of the phase applies (the document is done, tell the next step).

| Phase | Your document | Done if its status is | On reopening you set it to |
|---|---|---|---|
| `02` | `spec.md` | `<status:ready_for_plan>` · `<status:done>` | `<status:draft>` |
| `03a` | `plan.md` (its code half) | `<status:ready_for_test_plan>` · `<status:ready_for_tasks>` · `<status:done>` | `<status:draft>` |
| `03b` | `plan.md` (its test half) | `<status:ready_for_tasks>` · `<status:done>` | `<status:ready_for_test_plan>` — the code half stays closed |
| `04` | `tasks.md` | `<status:ready_for_implement>` · `<status:ready_for_validate>` · `<status:done>` | `<status:draft>` |
| `06` | `tasks.md` (the realization) | `<status:ready_for_validate>` · `<status:done>` | `<status:ready_for_implement>` |

**RO1 — what counts as an open input.** Four kinds, all in the folder of the cycle:

- **Bug report:** `bugfix-*/bug-report.md` with the `<status:bugfix_recorded>` status (written by `as-report-bug`). Its readers are `02` (behavior) and `03a` (realization) — the details are told by the bug report input rule.
- **Validation failure description (only for `06`):** `test-report/*/failed-validation-NN.md` with the `<status:fv_open>` status, its `<field:f_fv_phase>` field `06` — the validation could not bring the code to green with three fix attempts, or the fix needed a decision. The failure description describes a real stop, it does not send anyone back to a planning phase: a content error of the plan is a drift, not a reopening (RO5).
- **A previous document closed again** (only at `03a` and `04`): the phase before you reopened and closed its own document again **after** your closing — `02` the `spec.md` (for `03a`), `03b` the test half of `plan.md` (for `04`). This is how the reopening travels along the chain. You read it from git: which of the two phase-closing commits is newer (the first line):

  ```bash
  python3 <platform-scripts-mappa>/cycle_ids.py --commit specs/cycle-NN-<cycle-name> '(<the tag of the previous phase>|<the tag of your phase>)$' --subject
  ```

  (The script searches the cycle's commits by its folder: the old-numbered commits of a renumbered cycle too.)

  If the first line belongs to the previous phase (`02-spec`, respectively `03b-test-plan`), your document was made on an older base. In a No-VCS project ask the user whether the previous document changed since your closing.
- **A sent-back item** (only at `02`, `03a` and `03b`): an open `[ ]` item in the `*-input-from-next.md` of your phase — for `02` in `spec-input-from-next.md`, for `03a` and `03b` the item of `plan-input-from-next.md` whose `target phase` field is your phase. A later planning phase wrote it because it found a gap in your document (the send-back rule, NX1–NX5).

**RO2 — if the input belongs to an earlier phase, not to you.** A `<status:bugfix_recorded>` bug report is not incorporated by `03b`, `04` and `06`, nor by `03a` if the bug report changes behavior that the spec does not contain yet. Then **do not reopen your document**: STOP, name the input and the phase where the chain restarts, and give its command (`/as-write-spec`, respectively `/as-write-code-plan`, `input: @specs/<the folder of the cycle>`).

**RO3 — the course of the reopening.**

1. Say in one sentence which input you reopen your document for.
2. Rewrite the status of your document per the table above. **On reopening your entry gate also accepts the `<status:done>` status of the previous document** — the cycle may return here after the validation as well.
3. Incorporate the input per the rules of your phase: the bug report per the bug report input rule, the failure description as your own part (which task belongs to your phase), the change of the previous document closed again as in the normal course. You **extend** the approved content, you do not rewrite it; what does not change stays.
4. Close it the usual way: quality check, the user's explicit confirmation, the check of the write boundary, status writing, phase-closing commit. You rewrite the status of the input **in the same commit**: for a bug report `<status:bugfix_incorporated> (cycle-NN, <phase>)`, for a failure description `<status:fv_incorporated> (<phase>)` — if an earlier phase already rewrote it, you do not overwrite it. For a previous document closed again there is nothing to rewrite. For a sent-back item you close the item to `[x]` **before running your closing gate** (`→ incorporated: <where>`, or with a reason and the approval of the user `→ discarded: <why>`), and your closing message gives the command of the sender, from the `source` field of the item (NX5).

**RO4 — the reopening also stays inside the folder of the cycle.** A planning phase (`02`–`04`) writes only in the folder of the cycle on reopening too: into its own document, its question file, the handover files and the status field of the input. You do not touch the rest of the bug report and the failure description — they are evidence. The `<status:fv_closed>` status is not written by you: the failure description is closed by the next green validation.

**RO5 — re-running an approved document after `05` closed: a drift, not a rewrite (`02`, `03a`, `03b`).** If the user starts again on an already approved `spec.md` or `plan.md`, look at where the cycle is: is there a `cycle-NN: 05-analyze` commit (`python3 <platform-scripts-mappa>/cycle_ids.py --commit specs/cycle-NN-<cycle-name> 05-analyze` gives a hash), or has `06` run already (is there a `cycle-NN: T…` or `cycle-NN: 06-implement` commit: `… --commit specs/cycle-NN-<cycle-name> '(T|06-implement)'`). If yes, you **do not rewrite** the document: you offer to turn the requested change into a drift (the creator is then the user's request, according to the drift rules), and after the approval you carry the incorporation through. If the cycle is before the closing of `05`, you may modify it in a targeted way — only the requested change, you do not rewrite the document from the beginning.
