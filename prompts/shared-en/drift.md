<!-- Source note: the rule for changing the approved spec and plan — the boundary between
     a mechanical fix and a content change (drift), the drift files, the number, the
     lifecycle, the incorporation and the `Changes` log, and the start gate. Embedded
     per anchor: `06` and `07` take both anchors (they create drifts), `02`, `03a`,
     `03b` the `#drift-rules` anchor (re-running an approved document leads to a
     drift), `08` and the end of the cycle the `#drift-gate` anchor. In the PR round
     (`09a`) only a drift proposal is made, for a human decision. The quick-flow does
     not embed it: there is no drift there. On the machine side `drift-check.py`,
     `contract-guard.py` and `failure-counter.py` read the same format. Edit it in one place. -->
<!-- ANCHOR:drift-rules -->
### A change to the approved spec and plan: a mechanical fix or a drift (DR1–DR6)

The spec and the plan went through a serious approval. After the approval **no phase sends the user back** to the spec or the planning phase — that would mean starting the cycle over because of one change. Instead: **a mechanical error is fixed on the spot, a content change is an approved, numbered drift**, and the phase that discovered it carries it through.

- **DR1 — the boundary.** A change is **mechanical** if it does not modify what the cycle has to deliver, what we test, and what the expected result is: a missing `DoD-NN` identifier, a wrong cross-reference, a typo, a command cell of the machine-readable run table (the run text of `Prerequisite`, `Command` and `Cleanup`), resolving a difference between two documents in favour of the value already approved, and adding a **run prerequisite proven during the run** (an environment variable, a start flag, a port) to the `<sec:e2e_infrastructure>` / `<sec:environment_coords>` section of the plan, if it does not change the behaviour. This **can be fixed on the spot, without asking** — and `tasks.md` at any time, without a drift. **Content** is everything that changes the meaning of a `DoD`, the expected result of a scenario, the scope or the observable behaviour: something cannot be implemented the way we designed it; something was missed; a new requirement came. This is a **drift**.
- **DR2 — the boundary is guarded by a machine.** After the fix `contract-guard.py` compares the structure of the old and the new `spec.md`/`plan.md`: the text of the `DoD` rows, the expected result of the `TS-NN` blocks, the content columns of the run table (`Category`, `Type`, `<field:f_environment>`, `<field:f_phase>`, `Result file`, `Format`) and the selector tokens of the command (`-k`, `--tests`, `--grep`, the path of the test file). If any of these changed and no approved drift names it, `VERDICT: SUSPECT` — the fix is **not mechanical**: you restore the content part (`git checkout -- <file>`, then redo the mechanical part), and the drift route comes. The agent's judgement is not enough here.
- **DR3 — the files and the number.** The number is **cycle-level, and it identifies one change**, not one file: `drift-01` … `drift-99`, the next free number is given by `drift-check.py <cycle-folder> --next` (a `<status:drift_rejected>` number is taken as well). Files in the cycle folder: `spec-drift-NN.md`, `plan-drift-NN.md`, and the `## drift-NN` section at the end of `tasks.md`. A drift does not have to touch all three; the number is shared even then. In the header of the **file opening the chain** (the spec drift, or if the spec is not affected, the plan drift) the `**<field:f_drift_affected>:**` line is mandatory: `spec · plan: <status:drift_not_affected> — <why> · tasks`. **If the drift adds a new test scenario or test case**, its identifier must not collide with an existing number of either the spec or the plan (the two number separately): the next free one is given by `drift-check.py <cycle-folder> --next-ids` (`TS: TS-NN`, `TC: TC-NN`, the common maximum of the spec, the plan and the drift files + 1).
- **DR4 — the content and the approval.** A mandatory reason category: `<status:drift_reason_infeasible>` · `<status:drift_reason_missed>` · `<status:drift_reason_new>`. A `<status:drift_reason_new>` needs a justification of why it cannot wait until the next cycle — **your default recommendation is the next cycle** (the `Input from prev cycle` subsection of the target cycle in the roadmap). A **`DoD` weakening** (dropping, relaxing) is stated by the file in a separate, highlighted line (`**<field:f_drift_dod_weakening>:** YES — DoD-NN: …`): the approval here is the protection against test cheating, so it has to be visible. The lifecycle: `<status:drift_pending>` → `<status:drift_approved>` → `<status:drift_applied>`, or `<status:drift_rejected>` (the file and the number stay even then). The intermediate `<status:drift_approved>` state is needed because of interruptions: the decision exists, the incorporation is missing — the next start does not ask again, it finishes it. **Order:** spec → plan → tasks; the plan drift is made after incorporating the spec drift (the plan starts from the modified spec), the task section after the plan drift, and the user approves every part **in order**. The pattern of a drift file:

```md
<!-- INCLUDE:lang/drift.md#drift-sablon -->
```

- **DR5 — incorporation in place.** After approval the change goes into the original section, and the document stays the source of truth: for text, a heading, a list item and a `DoD` row the marker `(drift-NN)` goes at the end of the modified sentence; **no marker goes into a table row** (a marker written into a command cell would fail the cell check, and would break the run too) — the table row is tied to the drift by the log and by the `<field:f_drift_ids>` column of the drift file (`run-table: <Category>/<Phase>`). At the **end** of the document the `## <sec:changes_log>` log gets a row (if it does not exist yet, the incorporation creates it); the status of the document stays what it was. The `## drift-NN` section of `tasks.md` follows the task format of `04`, the task identifiers continue the existing numbering. After every incorporation: `drift-check.py <cycle-folder> --stage after-apply` — `exit 1` → the next part of the chain comes; `exit 3` → the marker or the log row of the listed item is missing, add it; `exit 0` → the drift is done.

```md
<!-- INCLUDE:lang/drift.md#modositasok-sablon -->
```

- **DR6 — who creates a drift.** `06` (the plan cannot be implemented the way it stands because of reality, or something was missed), `07` (the validation finds a content gap) and the user's request when re-running `02`/`03a`/`03b` on an already approved document. Not `05` (part of the planning: it fixes the document directly and puts the content question to the user), and not the helper commands. **In the PR round** there is nobody to approve: there the validation writes the drift proposal (`<status:drift_pending>`) and stops for a human decision. In one cycle at most **three** drifts can be born in the validation: at the fourth (`failure-counter.py <cycle-folder> --can-open-drift` → `exit 3`) the cycle does not converge — a stop, the user decides.

<!-- ANCHOR:drift-gate -->
### No run with a pending drift (DR7)

Before starting — after the context check, before the first step of the phase:

```bash
python3 <platform-scripts-mappa>/drift-check.py specs/cycle-NN-<cycle-name> --stage start
```

- **`exit 0`** → no pending drift, the phase can go.
- **`exit 1`** → there is a drift in the `<status:drift_pending>` or the `<status:drift_approved>` state, or an affected part of the chain is still missing: **the phase does not start.** Name the printed drift to the user, and that the phase opening the drift carries it through (its `<field:f_drift_created_by>` field says which) — that phase, restarted, continues the incorporation without asking. **If you opened the drift** (its `<field:f_drift_created_by>` field is your phase), the `exit 1` is not a stop: continue where it stopped — in the `<status:drift_pending>` state you ask for the approval, in the `<status:drift_approved>` state you finish the incorporation without asking.
- **`exit 3`** → the incorporation of a `<status:drift_applied>` drift is incomplete (an item without a marker or a log row): the output names them one by one — add them in the document (a mechanical fix), and run it again.
- **`exit 2`** → the header of a drift file is unreadable: report it, do not guess.
