---
name: as-validate-quick-flow
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN_quick-flow_<name>/spec-plan.md status: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<name>/tasks.md status: <status:ready_for_validate>"
output:
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/validation-report.md — the complete validation report (one chapter per round: the step table, the Findings), append-only; in the PR round under the pr-validate/ given by the caller"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/code-review.md — the review of the round (Must fix / Suggested / Nice to have), a separate file per round"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/validate-task.md — the fix worklist (only after a failed round)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failure-counter.json — the failure counter (a machine file, written by failure-counter.py)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failed-validation-NN.md — a failure description, if the validation waits for a human"
  - "On PASS: tasks.md status: <status:done>"
prev: as-quick-flow
subagents:
  - "agents/as-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/validate-gate-check.py — the entry (the statuses, the categories of the validation) and the gates of the round (tasks, review, round block, RUN1)"
  - "scripts/round-log.py — opening/closing the `## <sec:round> N` block + the round-NN folder"
  - "scripts/run-tests.py — running the tests from the project-level table of conventions.md (--table-source conventions --only …)"
  - "scripts/plugin-run.py — the plugin instances of the three validation anchors (before_validate, validate_scan, after_validate)"
  - "scripts/contract-guard.py — the contract integrity gate"
  - "scripts/failure-counter.py — the run log and the stop: at most three fix attempts"
  - "scripts/write-scope-check.py — the write scope of the fix (validation mode: snapshot + comparison)"
  - "scripts/failed-validation.py — the number and the closing of the failure description"
  - "scripts/test-inventory-check.py — the narrow doc-sync: the cycle's own tests (--record-quick-flow) and the inventory gate"
  - "scripts/ds22-gate-check.py — the narrow doc-sync's core gate"
  - "scripts/tc8-gate-check.py — the gate of test-conventions.md (only after the yes of QD6)"
shared:
  - "shared/review-checklist.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/validate-loop.md"
  - "shared/subagent-missing.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/quick-doc-sync.md"
---
# Quick-flow validation and code review
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

This is the validation of the simplified (quick-flow) cycles: the sibling of `07` (`/as-validate`), **built from the same shared parts** — the same round (fast tests → the static layer: the plugins of `validate_scan` and code review → heavy tests), the same round-type rule (a PASS only from a full round — or, in a cycle without a product change, from the support-code round, which runs only the fast tests), the same self-healing loop, the same stop and the same halt. It is the mandatory closing step of Phase 3 of the quick-flow, and it runs the same way in the PR round; between the two only the round folder differs. **How it differs from `07`:**

| | `/as-validate` (`07`) | `/as-validate-quick-flow` |
|---|---|---|
| the plan | `plan.md` | `spec-plan.md` (the spec and the plan are one document) |
| tests | the machine-readable run table of the plan (the `validate` rows) | the project-level table of `conventions.md`, filtered to the validation categories of `spec-plan.md` |
| did every prescribed test run | `RUN1` on the rows of the plan | `RUN1` on the listed categories |
| DoD gate, test review (`as-test-reviewer`), test report gate | yes | none — `spec-plan.md` has no `DoD-NN`, `TS-NN` and test file data sheet to measure against |
| the status write of the PASS | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` | `tasks.md` → `<status:done>` |
| the receiver of the failure description | the full flow: `06` (code) · `08` (generated documentation) · `drift-NN` (a decision at the level of the spec / `DoD`) | the quick-flow (`/as-quick-flow input: @…/failed-validation-NN.md`) |

---


<!-- INCLUDE:shared/list-format.md -->

## Input

The input of the prompt is the folder of the quick-flow cycle (`specs/cycle-NN_quick-flow_<cycle-name>`; for those started before the marker `specs/cycle-NN-<cycle-name>`). The validation needs `spec-plan.md` and `tasks.md` from this folder, and `conventions.md` in the root of the project.

The caller may give two parameters in the input (see "The parameters of the calling skill"): `round-folder: pr-validate` (the PR round) or `round-folder: dev-test` (the fix loop of the PR-less end of the cycle, after a failure of the dev test) — the round folder; without it **always** `validate`, so a manual `/as-validate-quick-flow` call never ends up in the folder of the PR round — and `may-fix: no` — without it the loop may fix. There is no other parameter: the validation is the same on the developer's machine and in the PR round.

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on. If there is a `plan.md` in the folder, the cycle belongs to the full flow: STOP, the right command is `/as-validate`.

0.a **A re-validation after incorporating a failure description.** If the input names a failure description (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md` — the closing message of phase 3 gives it like this when it closed by incorporating a failure description), this validation runs after the error was incorporated. **Check by machine** that the description is in the incorporated state:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - the named description is in the list → fine;
   - it is not in the list (`<status:fv_open>` or `<status:fv_closed>`) → **STOP**, and ask: the incorporation did not finish (the receiving phase did not write the `<status:fv_incorporated>` status), or the description is already closed.
   - **If the command names no failure description**, run the same for the `dev-test` and the `validate` folder too: if it finds an `<status:fv_incorporated>` description, proceed the same way, and say in one sentence that the command did not name it.
   - **The trace:** when the first round is opened, `round-log.py open` gets the `--revalidation <folder>/failed-validation-NN.md` (and if there was one, the `--revalidation-drift drift-NN`) flag — this way the header of the report and the first sentence of the verdict of the first round record why the validation runs again. This validation does not close the description: the description in `dev-test/` is closed by the cycle end with the green dev test , the one in `validate/` by the next green round.

1. **`conventions.md` existence check:** read `conventions.md` in the root of the project. If it does not exist, STOP — they should return to phase `00`.

2. **Working-tree check (only with VCS):** run `git status --short`. (In a No-VCS project it is skipped.)
   - **First look at the status of `tasks.md`.** If it bears a `[validate-loop]` marker, an earlier loop was interrupted: the uncommitted changes in the folder of the cycle (the marker of `tasks.md`, `test-report/` with the worklists of the rounds) are the **own, not yet committed state of the loop** (there is no intermediate commit during the loop). In that case **do not offer them for a commit** and do not ask — say in one line that you are continuing an interrupted loop, and go to point 4 of "Handling an interrupted run".
   - Otherwise: <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **In the PR round (`round-folder: pr-validate`) the version bump of the merge branch is expected to be uncommitted** (`VERSION`, the files of the project's sync command, `version-bump.json`): do not list it and do not ask — continue; and in a non-interactive run (the CI) you never ask here: any other uncommitted change is recorded in the report and the run continues.

3. **The prerequisite gate — with a script, not by reading files.** The two statuses, the `[validate-loop]` marker and the categories of the validation all come out of a single call (the script recognizes the quick-flow cycle from the absence of `plan.md` and the presence of `spec-plan.md`):

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → the validation can go. Among the `·` lines, the line of the **validation categories** gives the `--only` values of the tests (see "The tests in this skill").
   - **`exit 1`** → according to the ✗ points printed:
     - **the status of `tasks.md` is not `<status:ready_for_validate>`** (in the PR round, with `round-folder: pr-validate`, `<status:done>` without a `[validate-loop]` marker is **also acceptable**: the local validation has already passed; with the `validate` folder, the `<status:done>` of a validated cycle is accepted if there is no green full round after bringing in the main branch, or code changed since — the decision of `pr-round.py fresh`, with the synchronisation command when the synchronisation is missing) → Phase 3 is not closed yet: report it, and return to Phase 3 of `/as-quick-flow`;
     - **the status of `spec-plan.md` is not `<status:ready_for_tasks>` or `<status:done>`** → the spec-plan is not approved, or it was reopened: back to Phase 1 of `/as-quick-flow`;
     - **there is no `**<field:f_validation_categories>:**` field in `spec-plan.md`** → the validation does not know what to run; this is a gap of `spec-plan.md`: to be added in Phase 1 of `/as-quick-flow`. Do not make up the categories yourself.
     - **a `${…}` variable is set nowhere** (a listed category of the table of `conventions.md` references it, but it is neither in the environment nor in the `.alespec-secrets/` folder) → **stop before the round**, and name the variable to the user: it has to be set in `.alespec-secrets/<file>` (`NAME=value`) or as an env var. This is a missing piece of the environment, not the failure of the category — you open no round and start no fixer.
   - **The `PRODUCT-CHANGE` and `QUICK-CATEGORY` lines — the kind of the round.** The entry prints whether the cycle has a product change (`PRODUCT-CHANGE: yes|no — <reason>`; by the `## <sec:cv_support_code>` table of `conventions.md`), and next to `no`, whether there is a runnable quick category (`QUICK-CATEGORY: yes|no — <reason>`). **`no` + `yes` → a support-code round:** every round of the phase is `round-log.py open --type support`, and only the fast tests run (the quick categories of `<field:f_validation_categories>`); the static layer, the code review, the heavy tests, the trial deploy, the dev deploy, the tasks and report gates are left out — with a `<status:skipped> — no product change` line in the step table; green → PASS (`failure-counter.py … --result PASS --round-type support`), red → the usual fix loop, then a support-code round again. **`no` + `no`** → the full round runs, and the first line of the step table states: the cycle would be a support-code cycle, but there is no runnable quick category. **`yes`** → the full round. The decision belongs to the line of the entry — not to the exit code of `run-tests.py`, and not to your own judgement.

3.b **Does the cycle affect the deployment, and does the validation try it out — a machine decision.** `spec-plan.md` has no `<field:f_deploy_affected>` field: the fact comes from the diff of the cycle (since the main branch) and the file references of `spec-plan.md`, by the `files` rows of the `## <sec:cv_deploy_conditions>` table of `conventions.md` (it does not measure the `config` conditions here — the quick-flow has no configuration lifecycle table):

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --deploy-affected specs/cycle-NN_quick-flow_<cycle-name>
   ```

   The output is two lines: the fact (`DEPLOY-AFFECTED: yes|no — <reason>`) and the decision (`DEPLOY-TRIAL: yes|no — <reason>`; the **<field:f_deploy_trial>** field of `spec-plan.md`, written by the quick-flow based on the User's answer — **a missing field = `yes`**). The exit code belongs to the decision. `exit 0` → the full round runs a trial deploy after the heavy tests (step 3/b below; without a trial target `package-smoke` protects, and the review checks that the configuration of the smoke is deployment-like — the quick-flow has no configuration lifecycle table for the gate to compare it with); If the project also asks for a dev deploy during validation, the full round, after the trial deploy, also deploys onto the shared dev environment (step 3/c below, with the `<status:phase_dev_test>` rows of the project table); `exit 1` → the steps are skipped (for a cycle that is not affected; or with the plan's `no` decision — then the `package-smoke` row does not start either, its exempting row as step 3 describes), the report states it in one line. The decision goes into the first round block of the report.

3.c **HTTPS everywhere — a warning.** If `conventions.md` says `<field:f_https_everywhere>: yes`, one call lists the `http://` addresses of `spec-plan.md` (by the `HT1` rule of the full flow, with the `<sec:plan_http_exceptions>` list of `spec-plan.md`): `python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --http-only`. The output is a **warning**, it does not stop the round: write it in one line into the first round block of the report, and the review treats a mock / helper server started on plain HTTP as `Must fix`.

3.d **Confirming the dev deploy — once, at the start of the run.** `python3 <platform-scripts-mappa>/run-tests.py --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/round-01 --dev-deploy --dry-run` — `DEV-DEPLOY: <ui:mk_dd_yes>` (and the `<val-folder>` is not `dev-test`) → ask for the confirmation once, now, and wait for an explicit answer:
   <!-- INCLUDE:lang/07-validate.md#dev-deploy-megerosites -->
   The confirmation holds until the end of the run (in the rounds of the loop the step deploys again without a question); **no** → the validation does not start, the way to fill it in is `/as-project-setup deploy`. `DEV-DEPLOY: <ui:mk_dd_skip> — <reason>` → you do not ask. In the `dev-test` round folder you do not ask: the confirmation of the end of the cycle covers the rounds of the loop too.

4. **Runnability gate (PH2) — every row of the project-level table, BEFORE the round:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/round-01
   ```

   - **`exit 0`** → the validation can start;
   - **`exit 1`** → the printed cell holds something other than a command (an explanation, a parenthesised remark): this is a **mechanical** error — fix the cell in the table of `conventions.md` (only the command stays), leave the other columns of the row alone, and run it again.
   - **`✗ PS1`** → next to a `ready` deploy the project table has no `package-smoke` row, and no exception either (with the `no` decision of a cycle that affects the deployment it does not signal — that is why the call gets the round folder): the validation does not start — the deploy section of `/as-project-setup` adds the row or the exception.

<!-- INCLUDE:shared/python-cmd.md -->

---

## An early check of repeated failures

**Before you run anything:** if `specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/failure-counter.json` exists, query the state of the counter with the **read-only** mode of the script — **do not read/parse it by hand**:

```bash
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-folder> --status
```

If the number of fix attempts is already `3/3`, or an item has already failed twice, this is a **warning signal, not a stopping point**: write into your answer in one line that *"Attention: [Failed Item] has already failed [N] times — if it fails now as well, the loop stops and I write a failure description."*, then **continue** the validation (this is NOT a question, do NOT wait for an answer). The actual stopping is decided by the **exit code** of the logging run.

---

## What you have to do

Check that the implementation of the cycle is complete, correct **and has passed the review**. The validation is based on **four** sources:

1. **`spec-plan.md` — the goal, the technical outline and the testing strategy**: does the realization do what the spec-plan describes?
2. **`spec-plan.md` — `<field:f_validation_categories>`**: does every listed test category run and pass?
3. **`tasks.md`**: is every task in `[x]` status?
4. **The `as-reviewer` subagent — the code review**: did any open `<status:must_fix>` item remain in the diff of the cycle?

**Your role is a deterministic checker until a PASS, and an orchestrator in case of a FAIL.** If the validation finds a FAIL, you do **not** simply hand control back to the user, but **conduct a self-healing loop** (a fixer agent → the write-scope and the contract integrity gate → a re-validation), until there is a PASS — **for at most three fix attempts, on one shared counter**; in a non-fixable case you stop at once, and write a **failure description** for the quick-flow. The fixing is not done by you: according to the `fixer:` field of the item — for a test and plugin item the `as-implement-fixer`, for a review item the `as-review-fixer` subagent, from the worklist in the round folder.

> **Why it is mandatory here too:** the three phases of the quick-flow run the tests step by step, but without a review, a static check and machine evidence. This skill adds the same quality gate that the full flow has in `07` — the size of the quick-flow does not grow because of it, since the validation lives in a separate skill and is only loaded when it runs.

---

## The parameters of the calling skill

Part of the sections below (the round handling, the validation steps, the self-healing loop) is text shared by several validating skills: where it refers to the round folder, the plan file, the source of the tests, the receiving phases of the failure description or the status write of the PASS, the value in this table applies. **The shared text speaks with the names of the full flow** — in this skill the substitutions below apply (the same contract pattern as for the agents of the quick-flow, QF18).

| Parameter | Its value in this skill |
|---|---|
| the round folder (`<val-folder>`) — from the caller | `validate` (the default: `test-report/validate/`); `pr-validate` **only** if the caller gives it explicitly in the input (`round-folder: pr-validate` — the PR round); `dev-test` **only** at the call of the PR-less end of the cycle (`round-folder: dev-test` — after a failure of the dev test): then **the first round starts from the evidence of the dev test failure** — the failed items of the `results.json` of `test-report/dev-test/`, the error of the health check or the deploy with `diagnostics.log` — they go among the findings of the round with a `DT-NN` identifier, as `<status:must_fix>` items (the round is a FAIL after its own steps too, while a `DT-NN` is open); after the fix the green of the full confirmation round closes them, the real confirmation is the dev deploy of the full round (3/c: with the bumped version it deploys onto the dev environment and runs the dev test, always next to a `ready` deploy; every deploy of it opens a new attempt block in `dev-test-report.md`, and writes the result into the root of the folder too — after the green loop the end of the cycle does not deploy again); the *What failed* section of the loop's failure description refers to the last attempt block of the dev test report (`test-report/dev-test/dev-test-report.md`), it does not repeat the counts; the status write of the PASS is left out (the cycle is already `<status:done>`) |
| may it fix — from the caller | yes (the default); with `may-fix: no` the round runs up to the diagnosis, and at a failure it stops with a failure description, without a fix |
| the plan file (`<plan-file>`) | `spec-plan.md` — where the shared text mentions `spec.md`, the <sec:definition_of_done> or the <sec:testing_strategy> section of the plan, here the goal, the technical outline and the testing strategy of `spec-plan.md` stand; there is no `DoD-NN` identifier, the DoD table and the `--dod` line are left out |
| the source of the tests | the `## <sec:cv_test_execution>` table of `conventions.md`, filtered to the categories of the `<field:f_validation_categories>` field of `spec-plan.md` — the form of the command per "The tests in this skill"; there is **no** `as-test-runner` fallback (the `exit 2` of the runner is the 2nd non-fixable case here) |
| the round coverage (RUN1) | every category of the `<field:f_validation_categories>` appears in the `results.json` of the full round — measured by `validate-gate-check.py`; the skip and REST log gates built on the data sheets of the plan (SK1, RL1, RL2) are left out |
| the receiving phases of the failure description | the quick-flow: a code failure (`06`) that did not get green with three fixes → `tasks.md` (the fix as a new task); environment → no phase, a human decides. The value of `<field:f_fv_phase>` is `quick-flow: tasks.md`, the entry command is `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/failed-validation-NN.md`. The validation itself does not set a status |
| the route of a content change (`drift`) | **no drift:** the validation fixes `spec-plan.md` directly (both the mechanical and the content part) — the change is visible in git and in the "<sec:round_fix>" subsection of the round. A silent weakening of the tests and the expectations (removing a validation category, skipping a test) is signalled by `contract-guard.py` here too: if the weakening is deliberate, one sentence of the user is enough for it, and it goes into the report |
| the status write of the PASS | `tasks.md` → `<status:done>` (see "Status handling → PASS"); the status of `spec-plan.md` does not change |
| the version of the trial deploy and the dev deploy (`<trial-version>`) | empty — the script gives the cycle tag; in the fix loop of the end of the cycle (`round-folder: dev-test`) `--version <the bumped version>`; whether the cycle affects the deployment the script decides from the diff of the cycle (the `files` rows of the `## <sec:cv_deploy_conditions>` table of `conventions.md` — `spec-plan.md` has no such field); the `<status:phase_dev_test>` rows of the dev deploy come from the project table |
| the DoD gate (`dod-check.py`), `as-test-reviewer`, the test report gate | none — of the "DoD/tasks/report gate" step only the tasks and the gates of the round remain here (step 4), the test review is left out |
| the command of the validation | `/as-validate-quick-flow` — where the shared text mentions `/as-validate` or `07-validate` |
| the phase-closing commit | with the message format of the git section of `conventions.md` (see "Phase-closing commit") — not in the `cycle-NN: <phase-tag>` form |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Context loading rules

> **🔴 The principle: if there is a script for it, do not read a file.** The statuses, the open tasks, the round blocks, the verdict of the plugin anchors, the diff of the protected paths and the test counts all come from scripts. The raw test log, the plugins' reports and the `git diff` **must never get into the main context**, unless a gate explicitly directs you there.

- Read `spec-plan.md` — it is short, and here it is the spec and the plan in one: you need the goal, the technical outline, the testing strategy and the <sec:test_categories> section from it.
- Read `tasks.md`.
- **Read the review of the round (`test-report/<val-folder>/round-NN/code-review.md`) only if it has already run in this round** — and even then only the identifier and the first sentence of the items, for the table of the round and the worklist. The full text of the items is the input of `as-review-fixer`, not yours.
- Do not read the whole source code — only what is needed for a concrete check.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## The tests in this skill — the project-level table, for the listed categories

The shared steps (1/a fast tests, 3. heavy tests) run from the machine-readable table of the `<plan-file>`. In this skill the table is the project-level table of `conventions.md`, so the form of the command differs — **the other rules** (the exit codes, the environment in the step table, `EV6`/`EV7`, the evidence verbatim) **are the same**.

1. **The split at the start of the round — with the runner's own `--dry-run`.** Give **all** the validation categories printed by the entry gate with `--only`:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions \
     --only <category-1> --only <category-2> \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/round-NN --dry-run
   ```

   The output is `<category> [<type>] @ <environment>: <command>` per line — the ones of the `gyors` (fast) type are the categories of step 1, the ones of the `nehez` (heavy) type those of step 3.
2. **The command of step 1 and step 3** is the same without `--dry-run`, with the categories of the step (`--only` for every fast, or every heavy category; next to `--only` the `--type` does not filter, so you give the split). The heavy pass adds to the `results.json` of the fast pass (`--append`), so that the round is one piece of evidence. In a quick round only the fast categories and the failed category to be confirmed run — the same rule as in the shared round-type table.
3. **Exit codes, where this skill differs:** `exit 2` → the category is not in the table of `conventions.md` (a typo in `spec-plan.md`), or the table is missing: **the loop stops** (the 2nd non-fixable case) — for a typo the failure description names `spec-plan.md`, for a missing table the project configuration (a human decides, per `00`). `exit 3` / `exit 4` → the project-level table is faulty: a stop as well, the failure description names the table of `conventions.md`. **You do not touch `conventions.md`.**
4. **If the value of the field is `none`:** the test steps are left out (in the step table `<status:skipped> — spec-plan.md prescribes no test`), the static layer and the review run the same way, and the round coverage gate is left out.
5. **The skip is the same here (QT5):** the runner prints the `skipped` count per category. If a category has a skipped test, carry it into the step table of the round, and in the closing message say which test and what remained unproven that way — a skipped test is no evidence.

**Calling the `as-reviewer` (a contract substitution).** Beyond the input of the shared step 2/b, state explicitly in the call: *"a quick-flow cycle: in place of `plan.md` and `spec.md`, `spec-plan.md` (technical outline + testing strategy) is the plan and the spec; there is no `DoD-NN`."* The output is the same round folder (`round-NN/code-review.md`), and every other rule is the same as well (`MF-NN` identifiers, incremental writing, in a quick round the open items of the previous round).

**Calling the fixer agents.** `as-implement-fixer` and `as-review-fixer` get the same worklist as in `07`; state in the call: *"the contract of the cycle is `spec-plan.md` and `tasks.md` — you touch neither."*

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

### 4. The tasks and the gates of the round (without a DoD gate)

Open tasks, an open `<status:must_fix>` in the "<sec:round_findings>" table of the round, the round block ↔ `round-NN/` folder match, and the round coverage (RUN1: every category of the `<field:f_validation_categories>` in the `results.json` of the full round) — with a single call:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-folder> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → every gate checked is fine;
- **`exit 1`** → arrange the ✗ points printed (an open task in `tasks.md` → a failed element of the round, it goes onto the worklist; a category missing from `results.json` → run it, or record it in the step table as skipped, with a reason; a missing round block → `round-log.py`);
- **`exit 2`** → a non-existent cycle folder (a mistyped path).

`--require-review` is needed for the run **before the PASS**: there the last closed round has to be a full round, its review has to exist, and no open `<status:must_fix>` may remain. In earlier rounds leave it out.

> **What is deliberately not here:** the DoD gate (`dod-check.py`), the test content gate (`test-substance-check.py`), the test report gate (`report-gate-check.py`) and the test review (`as-test-reviewer`) build on the `DoD-NN`, `TS-NN` and test file data sheet structure of the plan, which `spec-plan.md` does not have. Against a vacuous test, here the review protects (the "Test coverage" point of the checklist) — if that is regularly not enough, it is a sign for the full flow.

<!-- INCLUDE:shared/validate-loop.md#loop-logging-limits -->

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/validate-loop.md#loop-core -->

### Phase-closing commit

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **The validation is not done when the status switches, but when the status switch is COMMITTED.** There is no intermediate commit during the loop; the closing commit happens **once**, at the end of the loop, **on every closing branch** (PASS and a stop) — you do not hand control back without a commit.

1. **The No-VCS gate:** if according to the `## <sec:cv_git_conventions>` section of `conventions.md` there is no version control, step 3 runs without a commit — the script gives only the closing tail.
2. **Arranging the status and the marker** according to the closing branch: at a PASS `tasks.md` → `<status:done>` (without a marker) + closing the failure descriptions; at a stop the failure description + the marker off (the status stays `<status:ready_for_validate>`).
3. **The commit — one call:** it is done by the `phase-commit.py --phase validate-quick-flow --message "<the message per conventions.md — the validation of the quick-flow>"` call of the closing message, with the commit format of the git section of `conventions.md` (as at the phase closings of the quick-flow), not `cycle-NN: <phase-tag>`: the closing gate (`validate-gate-check.py … --stage close`; no commit with a red gate; with a non-default round folder, `--folder <round-folder>`), secret protection, the version stamp, the folder of the cycle and the tracked files **modified** by the fixes of the loop (`git add -u`), the commit, the self-check (the commit line, the folder clean), finally the closing tail. A **new** file a fix created you give with `--add <file>` (the worklists of the rounds name it): in a commit without the fixes the validated and the committed code would differ. `exit 1` → it stopped without a commit, the output with the recommendation and the command; fix it, and call it again (at most 2 attempts). Two of its reasons are the user's decision, not a failure of the round: if the validated code differs from what the commit would take, for an untracked file in the validated code that the commit does not take you ask file by file whether it is part of the code (`--add <file>`) or a product of a test run (a `.gitignore` line and `--add .gitignore`, without re-validation), a file changed since the green round needs a new round; if under `specs/` there is an untracked path outside the folder of the cycle, deletion (and fixing the test) or — with the user's approval — `--keep <path>`.

You do **not** ask for a confirmation before the commit. **The phase boundary:** with printing the identifier of the commit the validation ends — you do not start the next step (the end of the cycle) in the same turn.

> **The stopping rule — BEFORE the commit, mandatory:** in `validation-report.md` every logged round has its own chapter. Check it deterministically:
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN_quick-flow_<cycle-name> --folder <val-folder> --stage close --conventions conventions.md \
>   --require-review
> ```
> If the script gives `exit 1` (there is no `## <sec:round> N` block, there are fewer closed round blocks than the rounds logged by the failure counter, a `round-NN/` folder is missing, or an open item remained), **STOP** — add the missing block(s) from the evidence available, and only commit afterwards. *(On the branch of the stop the `--require-review` may be omitted — there the round is not green.)*

### "Where we are" in the stopping messages

In the stopping messages towards the user show where the loop stands: the stuck element and the reason of the stop, referencing the state of the failure counter (`failure-counter.py … --status`):

```
<!-- INCLUDE:lang/07-validate.md#LC2-megallas-prefix -->
```

At the end of your answer you must place a direct, clickable link to `validation-report.md`.

---

## Status handling

> **The PASS is automatic, because it is based on deterministic checks (tests + the plugins of `validate_scan` + review). A user confirmation is NOT needed — do not ask for a confirmation before switching to `<status:done>` status.**

### PASS

Every test of the listed categories passed (with evidence, in the `results.json` of the round), every task is `[x]`, every plugin of `validate_scan` is `PASS` or `SKIPPED` (the report states the reason of a `SKIPPED`; an instance skipped by the User's decision — after `on_fatal: ask` — in a `⚠` line), the `after_validate` anchor did not stop, **the code review ran, and there is no open `<status:must_fix>` in the "<sec:round_findings>" table of the round**, and the two gates were clean after every fix.

> **🔴 The source of the PASS can only be a full round.** If the last round was **quick**, there is **no PASS**: start a full confirming round, and decide from its result. The check: `— <status:round_type_full>` stands in the header of the `## <sec:round> N` block to be closed, and the heavy test (or the reason of leaving it out), the static checks **and the code review that ran** appear in the step table. **The exception is the support-code round** (after the `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` lines of the entry): a green support-code round is a PASS — `— <status:round_type_support>` in the header, the lines of the fast tests and of the skipped steps in the step table; the closing gate measures again, and if a product change came meanwhile, the support-code round is not valid.

What to do:
1. **Close the `## <sec:round> N` block of the round** in `validation-report.md` according to **step 5**, with the `--final "PASS"` switch, then log: `failure-counter.py ... --result PASS --round-type full --timestamp "..."` (without a `--failed-item`). This closes the validation in the counter.
2. **Close the failure descriptions:** if there is a not yet closed `failed-validation-NN.md` under `test-report/<val-folder>/`, this green full round is the evidence that the described failures are gone:
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN_quick-flow_<cycle-name> \
     --folder <val-folder> --round N --timestamp "2026-08-10 11:40"
   ```
   It only closes the descriptions of this folder; the description of another check (the PR round, the dev test) is closed by the next green run of that check.
3. **Take the `[validate-loop]` marker off** (if the loop ran): the status of `tasks.md` switches to `<status:done>` — without a marker. You do not touch the status of `spec-plan.md`. The worklists of the rounds stay in the round folders.
3.b **The `after_validate` anchor** (see "The end of the validation — the `after_validate` anchor"): `plugin-run.py --point after_validate --round-dir <the folder of the green full round>` — `exit 0` → on; `exit 2` → **no PASS**: the stop branch (VD5), the anchor has already run.
3.c **The narrow doc-sync — only in the `validate` round folder** (`pr-validate` and `dev-test` skip it): the cycle's documentation before the commit, by QD1–QD8 below. Its stop (QD1, a red gate, the `exit 2` of `after_doc_sync`) → the PASS stands, but **no commit**: tell the User what is missing; after the fix this step runs again.

<!-- INCLUDE:shared/quick-doc-sync.md -->
4. **A single closing commit**, according to the procedure of the *Phase-closing commit* section — **mandatory**.
<!-- INCLUDE:lang/validate-quick-flow.md#zaro-uzenet -->
   > **Place the direct, clickable link of `validation-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`: the script's output is the end of the answer, nothing after it.

<!-- INCLUDE:shared/validate-loop.md#loop-fail-escalation -->
