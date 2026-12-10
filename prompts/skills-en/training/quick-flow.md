---
name: as-quick-flow
description: "(descriptions.json)"
output:
  - "specs/cycle-NN_quick-flow_<cycle-name>/spec-plan.md status: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<cycle-name>/tasks.md status: <status:ready_for_implement> → <status:ready_for_validate> → <status:done> (phase 4, the validation, in the same run)"
  - "specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/validation-report.md — the one-round training validation"
subagents:
  - "agents/as-researcher.md"
  - "agents/as-analyzer.md"
scripts:
  - "scripts/analyze-gate-check.py"
  - "scripts/phase-commit.py"
  - "scripts/plugin-run.py"
  - "scripts/validate-gate-check.py"
  - "scripts/training-round.py — the one-round training validation (phase 4)"
shared:
  - "shared/context-check.md"
  - "shared/path-format.md"
  - "shared/dereferencing.md"
  - "shared/conventions-change.md"
  - "shared/training-qf-validate.md"
---
# SDD (Spec-Driven Development) — Simplified (Lightweight) Flow (training version: one run — the model decides, the validation follows in the same session)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

> **Training version.** Phase 1 (`spec-plan.md`) and Phase 2 (`tasks.md`) close by the shared block above, without a ⛔ approval: you decide the name, the assumptions (`- [x] FT-NN — <value> — <reason>` `<status:training_model_decision>`), the open questions of a brainstorm, a suspicious value difference and trying out the deployment (`yes`). **The whole cycle is one run:** Phase 1 and Phase 2 close together with one commit, then Phase 3 and Phase 4 (the one-round validation) follow in the same session — no `/clear`, no new command in between. The closing message comes once, at the end. There are stops in training mode too: at outgrowing (switching the flow is the User's decision), at getting stuck, at an RP1 gate failure and at the write boundary (`OUTSIDE` — it protects the user's own changes).

## When to use this flow, and when the full alespec?

After taking on the task, **first decide on the flow**, and give a short reason. This flow fits if the task can be solved in 3-4 steps in one pass, is small and well bounded (a configuration, a simpler script, a smaller bug fix from a bug report or a failure description, local fine-tuning), and touches no multiple components or complex architectural decision. If it turns out mid-flow that larger code writing, multiple components, integration points or a data model, a risky refactor or thorough design is needed, **stop**, and recommend the full process (`/as-add-cycles`):

<!-- INCLUDE:lang/quick-flow.md#BS-flow-valtas-javaslat -->

Switching the flow is always the User's decision; you recommend and give reasons, but you do not switch on your own.

---

## Entry point — the call forms you may receive

`/as-quick-flow` without a parameter → you start from the goal. · `/as-quick-flow input: <one sentence>` or `input: @specs/<folder>/cycle-design-input.md` (of the cycle brought forward, after `/as-add-cycle-before-current`: the folder is the cycle's) → this is the starting point. · **An open input** (`input: @…/failed-validation-NN.md`, or a `<status:bugfix_recorded>` bug report / `<status:fv_open>` failure description in the cycle): reopen the document where the failure lies (a spec or plan failure: `spec-plan.md` → `<status:draft>`; a task or code failure: `tasks.md` → `<status:draft>`, the fix as a new task), carry it in, and rewrite the input's status in the phase-closing commit (`<status:bugfix_incorporated> (cycle-NN, quick-flow)` · `<status:fv_incorporated> (quick-flow)`). · **A bug without a bug report:** stop, and recommend `/as-report-bug` (from a brainstorm: `/as-report-bug brainstorm: NN`).

**Taking over a brainstorm (QF16)** (`/as-quick-flow brainstorm: NN`): `ls -1 .as-brainstorm/brainstorm-NN-*.md`, then the `<sec:bs_goal_question>`, `<sec:bs_facts>`, `<sec:bs_decisions>` and `<sec:bs_open_questions>` sections. The goal, the facts and the decisions are ready inputs; you decide the open questions. If `<sec:bs_cycle_split>` lists several cycle candidates, or names `/as-report-bug`, stop.

---

## 1. Principles and directory structure

*   **Cycle folder:** `specs/cycle-NN_quick-flow_<cycle-name>/` (QF22) — in it **exactly two** documents, `spec-plan.md` and `tasks.md`, both with a `<field:f_status>` field in their header (QF2). There is no `plan.md`: its role is taken by the technical sketch of `spec-plan.md` (QF21).
*   **Document-driven development:** before Phase 1 and Phase 2 are closed you write no code, and you change nothing outside the cycle folder (except the cycle's own roadmap row), even if the User asks for it: the request goes into the technical sketch. Updating the main `README.md` is always part of the plan.
*   **Language and voice (AV1):** the documents follow the **Output language** block; identifiers stay in English. You do not copy the skill's imperatives and the `🔴` marking: you write decisions, in a descriptive tone.

<!-- INCLUDE:shared/path-format.md -->

> **This flow's ONLY mandatory content gate (QF11):** `--paths-only` on the `spec-plan.md` / `tasks.md` pair, before closing Phase 1 and Phase 2 (it also checks the `<field:f_version_step>` field, VS1). The other gate scripts do not run here — except when the cycle touches the test table of `conventions.md`: then before closing Phase 2 `run-tests.py --table-source conventions --lint` (PH2). If you need another gate, that is the sign of outgrowing.

<!-- INCLUDE:shared/dereferencing.md -->

> **Even stricter here (KX2):** `spec-plan.md` is the **single** execution truth — its technical sketch and testing strategy carry the resolved values (commands, URLs, payload, coordinates).

<!-- INCLUDE:shared/conventions-change.md -->

> **In this flow (GC1):** the technical sketch records the new content of the affected section of `conventions.md`, the update is a separate task, and the Phase 3 test already runs with the updated file.

---

## 2. Starting a new development cycle

1. **Git (QF1):** the parameters come from the `## <sec:cv_git_conventions>` section of `conventions.md`. In a No-VCS project every git operation is skipped, the phases close by rewriting the status field. Otherwise `python3 <platform-scripts-mappa>/git-preflight.py --json` — `dirty` → ask whether to commit first; `pull` → `python3 <platform-scripts-mappa>/git-preflight.py --pull`; `foreign-cycle` → ask whether you continue in that cycle; `resume` → you stay. The commit message follows `conventions.md` (the `cycle-NN: <phase-tag>` form is not used here).
2. **Goal (training mode):** if the call does not give the goal, ask for it in one single question; you decide every other point, and write the assumptions under the `## <sec:spec_assumptions>` part of `spec-plan.md`. Weigh the flow size all along.
3. **Cycle number (BQ2):** `python3 <platform-scripts-mappa>/cycle-open.py --next --flow quick-flow --json` — `exit 2` → pass its output on verbatim, and stop.
4. **Name and branch:** you choose the name (lowercase, hyphenated, e.g. `add-health-check`), then `python3 <platform-scripts-mappa>/cycle-open.py --create <name> --flow quick-flow --json` opens the branch and the folder (in No-VCS only the folder; `exit 2` → pass on the output's suggestion). **In a bug-fix cycle** (the input is a `bugfix-01/bug-report.md`) the name is `cycle-NN.M_bugfix_quick-flow_<cycle-name>`, and `as-report-bug` has already created the folder, the branch and the roadmap row: this and the next step are skipped, the reproducing test is the fix's `[RED]`.
5. **Roadmap (QF6):** if `specs/roadmap.md` exists, the cycle gets a row before the `roadmap_insert_before` heading (without it, at the end); if items shifted (`renumbered`), the closing message says:

   <!-- INCLUDE:lang/quick-flow.md#BS-roadmap-sor -->

   If `specs/roadmap.md` does not exist, do not create it; the closing message reports it in one line.

---

## 3. The SDD Workflow — four phases in one run

There is no jumping ahead between the phases; the phase boundary is marked by the **committed status field** (QF2/QF4) — it survives an interruption and `/clear`. On return the `RESUME:` line of the entry decides the phase; you do not reopen a closed phase. **In training mode** the phases follow one another without a stop; the status field still marks where an interrupted run goes on.

### Phase 1: Specification (`spec-plan.md`)

*   **Header:**

    ```md
    # Cycle NN: <title>

    **<field:f_status>:** `<status:draft>`
    **<field:f_version_step>:** _<only for a `MAJOR` approved by the user: `major` (signal: retiring a contract element, retiring a compatibility version, a contract change without the old version, a destructive schema migration — you ask); otherwise the line is left out>_
    ```

*   **Input from an earlier cycle:** you decide the open items of `spec-input-from-prev.md` and of the previous cycle's `spec-input-for-upcoming.md`: built in (`[x] … → built in: cycle-NN_quick-flow_<cycle-name>/spec-plan.md`) or passed on to the end of your own `spec-input-for-upcoming.md` (`[x] … → passed on: …`).
*   **Content:** the goal and the working logic; parameters and naming schemes; a **technical sketch** (3-6 points, within the spec's scope): the affected files, on a replace/rename **every occurrence** (`grep -rn '<pattern>'`), the signatures of the key elements, the `<sec:execution_order>`, the main error branch; if the sketch would need a separate design round, that is the sign of outgrowing. In a layered project the affected layer per the `## <sec:cv_architecture>` section of `conventions.md`; with HTTPS the source of the trusted CA and a negative test (unknown CA → rejected). The plan for updating `README.md`.
*   **🔴 Test categories (QF23):** at the end `## <sec:test_categories>` + one line: `**<field:f_validation_categories>:** <from the vocabulary of conventions.md> · **<field:f_dev_test_categories>:** <…>` (the second only with a deploy section). It cannot be left empty: if there is nothing to run, `none` + half a sentence of reason.
*   **🔴 Affected inventory tests (QF25):** if `docs-generated/test-inventory/` exists, from the categories' indexes you pick the existing tests the cycle affects: `## <sec:qf_inventory_tests>` + a `| TI | Test file | Why affected |` table (live `TI-…` items, their categories among the `<field:f_validation_categories>`), or `none` + a reason. You do not write to the inventory; the cycle's new tests stay its own tests (in Testmo the cases of `cycles/<cycle>/automated`). The entry gate of the validation measures it.
*   **Testing strategy** (free text, but these cannot be left out):
    *   **🔴 <field:f_target_env> (QT1 · EV1)** is the first line: `local` / `remote` / `local + remote`. For a non-local target (EV3/EV5) the target host literally in the command, before it a reachability probe to the same host, `localhost` / `127.0.0.1` only behind a declared port-forward.
    *   **🔴 Scope label (QT2):** on every test step `[local]` or `[remote]` (EV8); `remote` if it addresses even one non-local component.
    *   **🔴 Assertion (QT3 · TD7):** every step states in one sentence what it checks and why, referring to a goal or DoD point; next to it the probe, the command with a selector and the expected result.
    *   **🔴 A vacuous test is not a test (QT4 · TB1)**, and **🔴 `skipped` is not evidence (QT5 · SK1)**: every test must fail on a wrong implementation; you state a skipped test before closing.
    *   **`specs/test-conventions.md` (TC1):** if it exists, bring in the needed items self-containedly with their recipe data (`_(source: test-conventions.md R03)_`); you do not write the file. You do not plan a test that creates or deletes a real, shared resource (`<status:scope_shared_remote>`): one row in the decision table. The cleanup deletes only what the test run itself created — it does not touch existing project elements or shared resources.
*   **Before closing:** a consistency check (paths, hosts, ports, names — on a difference you choose the correct one), then the **RP1 gate** (`--paths-only`; not `0` → fix, run again), then `python3 <platform-scripts-mappa>/run-tests.py --deploy-affected <the cycle folder>`: `DEPLOY-AFFECTED: yes` → `**<field:f_deploy_trial>:** yes — <reason>`.
*   **Phase closing (training mode: no separate commit):** the status of `spec-plan.md` is `<status:ready_for_tasks>`, and Phase 2 follows right away — its closing commit takes both documents. The write boundary of that commit: `exit 1` (`OUTSIDE`) → ask the User about the listed files one by one (theirs → `--keep <file>`; yours → restore to the `Alap:` line), and call it again. On the No-VCS branch the commit is skipped. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

### Phase 2: Task list (`tasks.md`)

*   **Entry phase gate (QF4):** if the `<field:f_status>` field of `spec-plan.md` (in an old cycle `spec.md`) is not `<status:ready_for_tasks>`, **STOP**.
*   **Content:** a `**<field:f_status>:** <status:draft>` header, a list that can be ticked off (`- [ ]`) in the execution order of the technical sketch. If the sketch is incomplete, that is a spec gap: back to Phase 1. The test steps come **before** the documentation update, with the `[local]` / `[remote]` label, the assertion, the probe, the command with a selector and the expected result; you check that a resource exists only after the step that creates it. The **regression run** is a separate, last step (QT6).
*   **Closing:** a consistency check against `spec-plan.md` (that one prevails), the RP1 gate on the pair, then the status of `tasks.md` is `<status:ready_for_implement>` and `python3 <platform-scripts-mappa>/phase-commit.py --phase quick-flow-2 --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<the message per conventions.md>"` — one commit for `spec-plan.md` and `tasks.md`. Then Phase 3 follows right away.

### Phase 3: Implementation

*   **Entry phase gate (QF4):** if the status of `tasks.md` is not `<status:ready_for_implement>`, **STOP**.
*   **Way of working:** only by `tasks.md`, **in one run** (IM1), you tick off every line at once (`- [x]`). After a replace/rename search again for the old form (`grep -rn '<old pattern>'`). **🔴 One run = one identifiable test (QT6 · CK1/TX1):** with a selector (`pytest tests/test_cert.py::test_renewed_cert_served`, `npm test -- -t "<test name>"`); on a failure fix, and the same step again; a skipped test is not green.
*   **Getting stuck:** if the same failure stays after 2-3 fix rounds, stop, summarize it (what you tried, the exact error message, your hypotheses), ask targeted questions broken down into a decision or data, and **⛔ wait for the User's answer**.
*   **A spec error:** you do not deviate silently: back to Phase 1, `spec-plan.md` to `<status:draft>`, fix, close again without approval (RP1, `<status:ready_for_tasks>`, commit), the change goes into the decision table.
*   **Closing:** the quick checks: `plugin-run.py --point implement_check --round-dir specs/<cycle>/test-report/implement` (`exit 1` → fix your own code, again with `--attempt <n> --only <instance>`, at most 3 attempts; the `FAIL_FATAL` warning in the closing message; <!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->) → `tasks.md` status `<status:ready_for_validate>` → the closing commit and the closing message are one call: `phase-commit.py --phase quick-flow-impl --cycle <the cycle folder> --message "<the message per conventions.md>"` (a new file: `--add <file>`; `exit 1` → the output's to-do, `--keep` only with the user's approval) — its next step (`/clear`, `/as-validate-quick-flow`) is **not** passed on: **Phase 4 follows in this session**. **🔴 The validation is mandatory:** its PASS (or training acceptance) writes `<status:done>`.
*   **The documentation — the narrow doc-sync (QD1–QD8):** the generated documentation (`docs-generated/`) is updated by the PASS path of Phase 4 (the validation) before the closing commit; in the three phases you write only the hand-written documentation (`README.md`). The quick-flow adds nothing to the test inventory.
*   **Done when:** the tests are green step by step and in the regression run (the skipped ones stated); `README.md` is done (the generated documentation is updated by the narrow doc-sync of Phase 4); Phase 4 closed with PASS or a training acceptance, and the roadmap row is closed (QF6). **⛔ Then the merge branch (QF24)** per the `## <sec:cv_review_and_merge>` of `conventions.md`: `PR submission: no` → `/as-merge-deploy-test`, `yes` → `/as-create-pr` → `/as-merge`. In No-VCS the branch is skipped, the version is bumped by `version-bump.py specs/<cycle-folder> --no-vcs` before the roadmap closing.

### Phase 4: Validation — in the same session

*   **Entry:** `python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder validate` — `exit 1` → by its ✗ points (back to the phase it names); the line of the **validation categories** gives the `--category` values; `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` → `--type support`. Then the runnability gate: `python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/round-01` (`exit 1` → only the command stays in the printed cell of `conventions.md`, run it again).
*   **The round:** by the block below. The commit of the validation is the command printed by `close` / `accept` (`phase-commit.py --phase validate-quick-flow`); its output carries the merge branch.
*   **The closing message of the run — once:** the table of your decisions (phases 1–2), then the closing message of the block below.

<!-- INCLUDE:shared/training-qf-validate.md -->

---

## 4. Stopping rules — and the stated counterpart (IM1)

**In training mode no agent starts** (`as-researcher`, `as-analyzer`): the main agent works. The flow stops only in these cases:

| Case | Where | What to do |
|---|---|---|
| Entry status gate (QF4) | at the start of Phase 2 and Phase 3 | STOP, and report it |
| Outgrowing | anywhere | recommend the full alespec process, and stop |
| RP1 gate failure | before a phase closing | fix the paths, and run again |
| Write boundary (`OUTSIDE`) | phase closing | you ask about the listed files one by one |
| Getting stuck | Phase 3 | targeted questions, then wait for the answer |
| Validation stop (environment, `exit 2` / `exit 4`) | Phase 4 | the printed reason; after its fix `/as-validate-quick-flow` continues |

**Outside these there is no stop (IM1):** ticking off a task is not the end of a phase; there is no per-task report or "may I continue?" question; the run goes from Phase 1 to the end of Phase 4, and the closing message comes once, at the end.
