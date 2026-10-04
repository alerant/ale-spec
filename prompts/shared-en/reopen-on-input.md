<!-- Source note: REOPENING a done document when an open input exists — a shared
     rule for the `02`, `03a`, `03b`, `04` and `06` phases. Included at the end of the
     phase's entry section. The `bugfix-input.md` (the bug report as input) and the
     input block of the validation failure description (`validation-failure-input.md`)
     build on it: those tell WHAT the phase carries over from the input, this one tells
     WHEN it reopens its already done document. Without an input the current stop rule
     of the phase is unchanged.
     Edit it in one place. -->
### If your document is already done: reopening on an open input (RO1–RO4)

On a rerun your own document may already stand on a closed status. Then you **do not stop right away**: first look at whether an open input waits in the cycle. If yes, you reopen your document, incorporate the input, and close it the usual way. If not, the current stop rule of the phase applies (the document is done, tell the next step).

| Phase | Your document | Done if its status is | On reopening you set it to |
|---|---|---|---|
| `02` | `spec.md` | `<status:ready_for_plan>` · `<status:done>` | `<status:draft>` |
| `03a` | `plan.md` (its code half) | `<status:ready_for_test_plan>` · `<status:ready_for_tasks>` · `<status:done>` | `<status:draft>` |
| `03b` | `plan.md` (its test half) | `<status:ready_for_tasks>` · `<status:done>` | `<status:ready_for_test_plan>` — the code half stays closed |
| `04` | `tasks.md` | `<status:ready_for_implement>` · `<status:implement_in_progress>` · `<status:ready_for_validate>` · `<status:done>` | `<status:draft>` |
| `06` | `tasks.md` (the realization) | `<status:ready_for_validate>` · `<status:done>` | `<status:ready_for_implement>` |

**RO1 — what counts as an open input.** Three kinds, all in the folder of the cycle:

- **Bug report:** `bugfix-*/bug-report.md` with the `<status:bugfix_recorded>` status (written by `as-report-bug`). Its readers are `02` (behavior) and `03a` (realization) — the details are told by the bug report input rule.
- **Validation failure description:** `test-report/*/failed-validation-NN.md` with the `<status:fv_open>` status (written by the validation when it waited for a human). It is yours if the user handed it to you as input (`input: @…/failed-validation-NN.md`), or if its `<field:f_fv_phase>` field names your phase.
- **A previous document closed again** (only at `03a` and `04`): the phase before you reopened and closed its own document again **after** your closing — `02` the `spec.md` (for `03a`), `03b` the test half of `plan.md` (for `04`). This is how the reopening travels along the chain. You read it from git: which of the two phase-closing commits is newer (the first line):

  ```bash
  git log --oneline -E --grep='^cycle-NN: (<the tag of the previous phase>|<the tag of your phase>)$'
  ```

  If the first line belongs to the previous phase (`02-spec`, respectively `03b-test-plan`), your document was made on an older base. In a No-VCS project ask the user whether the previous document changed since your closing.

**RO2 — if the input belongs to an earlier phase, not to you.** A `<status:bugfix_recorded>` bug report is not incorporated by `03b`, `04` and `06`, nor by `03a` if the bug report changes behavior that the spec does not contain yet; a failure description that names an earlier phase and was not handed to you is not yours either. Then **do not reopen your document**: STOP, name the input and the phase where the chain restarts, and give its command (`/as-write-spec`, respectively `/as-write-code-plan`, `input: @specs/<the folder of the cycle>`). A failure description naming a later phase is not a reason to reopen — the current stop rule applies to it.

**RO3 — the course of the reopening.**

1. Say in one sentence which input you reopen your document for.
2. Rewrite the status of your document per the table above. **On reopening your entry gate also accepts the `<status:done>` status of the previous document** — the cycle may return here after the validation as well.
3. Incorporate the input per the rules of your phase: the bug report per the bug report input rule, the failure description as your own part (which task belongs to your phase), the change of the previous document closed again as in the normal course. You **extend** the approved content, you do not rewrite it; what does not change stays.
4. Close it the usual way: quality check, the user's explicit confirmation, the check of the write boundary, status writing, phase-closing commit. You rewrite the status of the input **in the same commit**: for a bug report `<status:bugfix_incorporated> (cycle-NN, <phase>)`, for a failure description `<status:fv_incorporated> (<phase>)` — if an earlier phase already rewrote it, you do not overwrite it. For a previous document closed again there is nothing to rewrite.

**RO4 — the reopening also stays inside the folder of the cycle.** A planning phase (`02`–`04`) writes only in the folder of the cycle on reopening too: into its own document, its question file, the handover files and the status field of the input. You do not touch the rest of the bug report and the failure description — they are evidence. The `<status:fv_closed>` status is not written by you: the failure description is closed by the next green validation.
