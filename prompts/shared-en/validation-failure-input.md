<!-- Source note: the validation failure description (`failed-validation-NN.md`) as an
     input. Inlined by the 02, 03a, 03b, 04, 06 and 08 skills. It tells WHAT the phase
     carries over from the description; WHEN it reopens its already done document is
     told by `reopen-on-input.md` (RO1–RO4). The quick-flow does not inline it (its size
     is a limit): it carries a one-sentence input rule instead. Edit it in one place. -->
**A validation failure description as an input (`failed-validation-NN.md`, VF1–VF3).** If the validation waited for a human, the work to be done is recorded by a phase-independent failure description under the `test-report/<folder>/` of the cycle (`validate/`, `pr-validate/`, `dev-test/`). The receiving phase works from it — the validation itself did not set a status on the design documents.

- **VF1 — when it is yours.** The description has the `<status:fv_open>` status, **and** either it was handed to you as input (`input: @…/failed-validation-NN.md`), or its `<field:f_fv_phase>` field names your phase. Read it in full: the *What failed* and the *Which phase the failure may be in* sections are your task, the *What the loop tried* tells what did not lead anywhere — do not try the same once more. With several open descriptions read all of them, in the order of their numbers.
- **VF2 — what you carry over.** Only the part that belongs to your own phase, by the rules of your phase:
  - **`02`:** the acceptance criterion (`DoD-NN`) or the test case of the spec that is contradictory, incomplete, or would only turn green by changing it — on the level of behavior, agreeing the decision with the user;
  - **`03a`:** the wrong coordinate, planned change or configuration;
  - **`03b`:** the wrong or incomplete test scenario, the row of the machine-readable run table (placeholder, environment, a missing run detail) or the data sheet of the test file;
  - **`04`:** the missing or wrong task;
  - **`06`:** the fix of the code — the failed test or item of the description is the target of the fix; you do not weaken the test or the acceptance criterion here either;
  - **`08`:** the deviations of the generated documentation that the gate of the doc sync named — as new items in `doc-sync-plan.md`, and the green gate is the evidence.

  If you see that the failure is not in your phase, do not incorporate it: say so, name the phase where the chain restarts, and give its command (`input: @…/failed-validation-NN.md`) — the description is a suggestion, the decision is yours.
- **VF3 — the trace of the incorporation.** You write the **Status** field of the description as `<status:fv_incorporated> (<phase>)`, in your own phase-closing commit; if an earlier phase already rewrote it, you do not overwrite it. You do not touch the rest of the description — it is evidence. You do not write the `<status:fv_closed>` status: that is written by the next green run of the check that created the description. After your closing, the chain returns to the validation the usual way.
