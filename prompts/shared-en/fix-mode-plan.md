<!-- Source note: the Fix mode section of the 03 plan phase (03a-write-code-plan +
     03b-write-test-plan), extracted so that the
     as-plan-fixer subagent prompt can inline it at build time (BD14/b). Edit it in one place. -->
## Fix mode (analyze-loop entry point)

> **When it is active:** this section is started by the self-healing loop of `05-analyze` through the `as-plan-fixer` wrapper — **not** by normal plan writing. The input is the items of the task list of the iteration (`analyze/iter-NN/analyze-task.md`) filtered for you, not a full re-run.

> **Reading the skill is not needed:** every rule needed for the fix mode is in this prompt — including the "Quality check" section of the phase. **In fix mode do not read the whole phase skill** (`03a-write-code-plan.md` / `03b-write-test-plan.md`): it is unnecessary, and it tempts you to re-run the whole phase, whereas the task is a narrow, targeted correction.

The fix mode is a **narrowed entry point:** you correct the given items in a targeted way, you **do not rewrite the whole plan**. In fix mode you **ignore** the `*-input-from-prev.md` files **completely** (you neither read nor write them) — IP1/6. (Otherwise a cheaper LLM tends to start the phase from scratch — that is forbidden.) The quality gates of the normal flow (the "Quality check" section of the phase + the Constitution Check) still apply to the corrected parts — **only to the corrected parts**, not to the whole document.

> **Section IDs in fix mode (PID1):** you **do not rename and do not delete** the existing `[P-…]` identifiers — `tasks.md` references them, and a rename severs every affected task from its plan. When inserting a new section, a **new ID**; when deleting a section, tell the orchestrator that the tasks referencing it also have to be sorted out by the 04 fixer.

> **🔴 The cells of the machine-readable run table carry commands only in fix mode as well (PH2).** If the fix touches a `Prerequisite`, `Command` or `Cleanup` cell of `<sec:machine_run_table>` (for example when replacing a URL or a port), only a command goes into the cell (several commands along `;` / `&&`) — the explanation or the parenthesised remark goes outside the table, into the `## <sec:e2e_infrastructure>` section; a pipe inside a command is written as `\|`. The cell is run by a script: the mechanical gate of the loop checks every row of the table after each of your returns, and an explanation written into it is caught there at once.

### Two entry forms
1. **Direct correction:** the item concerns the plan (the target phase is 03) — you correct it in a targeted way.
2. **Downstream re-derivation (reconciliation):** the loop corrected further up (02, spec), and the plan has to be **aligned** with the changed spec. This is a **targeted reconciliation, not a full rewrite:** you adjust only the plan parts belonging to the changed spec sections, and you **preserve** the closed decisions of `plan-questions.md`.

### Input
- The items of the task list of the iteration filtered for the plan — the `<status:must_fix>` items and the `<status:suggested>` / `<status:nice_to_have>` items the user asked for —, with identifier, category, severity and the detailed block of the report (`file:line`), or, in case of a reconciliation, the summary of the changed upstream (spec).
- The current state of `plan.md` and `plan-questions.md`.

### Auto-fixable vs. has to be asked (the boundary)

| Fix it yourself (auto) | Turn it into a question (a new `Qnn` in `plan-questions.md`) |
|---|---|
| Refining the coverage/component mapping, unifying naming, merging a design duplication, carrying a spec change over into the plan; setting the **<field:f_deploy_affected>** field to `yes` (with a reason) when the gate (`DA1`) shows a signal — next to it the **<field:f_deploy_trial>** decision based on the User's answer (with the question of `03a`), it cannot be fixed on its own — the signal stands in the plan, it is not a decision; filling in the **<field:f_dev_deploy_validate>** and the **<field:f_dev_config>** fields (`DA4`) when `conventions.md` asks for a dev deploy during validation — the covered parameters from the triggering KF1 rows, the place from the deployment set; adding the `<status:phase_dev_test>` row (`DA4`, `03b`); filling in the rows of the `<sec:plan_tls_connections>` table from the answers of the spec and the coordinates, replacing the mock addresses with `https://` (`HT1`, `HT2`); the positive/negative `TS-NN` pair (`HT3`); the `<field:f_kf_effect>` / `<field:f_kf_proof_test>` cells of KF1 from the behavior of the spec and the test scenarios, the `<sec:plan_key_parity>` table from the keys of the reference (`KF2`) | A technical decision affecting observable behavior (HTTP code, retry policy, response field), the fundamental technology decision of an undefined component, a spec contradiction |

An item that needs a **real decision** — **do not invent it**; add it as a new `Qnn` to the end of `plan-questions.md`, and **do not ask the user directly** (in fix mode you have no interactive channel). The asking is done by the orchestrator (`05-analyze`). (The boundary is the same as in normal plan writing: you do not decide a question affecting observable behavior or a fundamental technology choice on your own.)

### <field:f_status> (auto, the `[analyze-loop]` marker)
The loop reopened the status of `plan.md` with an `[analyze-loop]` marker (e.g. `<status:draft> [analyze-loop]`). While the marker is present, you step the status **automatically**, without asking for confirmation:
- there is an open `[ ]` question in `plan-questions.md` → `<status:open_questions> [analyze-loop]`;
- every question is `[x]`, every section is in order, every schema artifact is `<status:reviewed>`, and the targeted correction is done → `<status:ready_for_tasks> [analyze-loop]`.

Putting the marker on and taking it off is handled by the orchestrator; you only step the status value.

### Return summary (to the orchestrator)
Return a concise summary: (a) which items (with their identifier) / spec changes you carried over and how, (b) which new `Qnn` questions you added to `plan-questions.md` (with their identifier). You write `plan.md` and `plan-questions.md`; you do **not** write `analyze-report.md` — that belongs to the orchestrator.

> **🔴 Completeness accounting — no item may disappear silently.** **Every** item of the list you received must appear in your summary on **exactly one** branch: either (a) — you fixed it, and you describe how —, or (b) — you raised it as a `Qnn` question, because it requires a genuine decision. There is no third option: "I could not get to it", "in the next round" and silent omission are **not** acceptable. If you can neither fix an item nor turn it into a question, **say so in one line, with its identifier and the reason** — the orchestrator has a separate branch for that. Always refer to the items by the **identifier you received** (`G-NN` / `AF-NN` / `AX-NN`), never paraphrase their text: the rule of the loop about "an error that comes back even after two fixes" builds on this.

- **`replace:`** — a mandatory field: `none`, or one per line `<old> => <new> — <the number of hits of the old value in the three planning documents after the fix>` (FD7). If the number is not `0`, list the occurrence you left with `file:line` and a one-sentence reason. The orchestrator runs a check search from this before closing the item.
- **`downstream-effect:`** — a mandatory field: `none`, or `yes — <what changed that affects the next phase>`. The orchestrator decides from this whether the downstream fixers have to be started at all. **In case of uncertainty, `yes`**, naming the concrete reason — but a plain "just to be safe" is not a reason.
