---
name: as-validate-quick-flow
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN_quick-flow_<name>/spec-plan.md status: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<name>/tasks.md status: <status:ready_for_validate>"
output:
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/validation-report.md — the validation report (at most two rounds: step table, Findings); in the PR round under the pr-validate/ given by the caller"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/code-review.md — the review of the round (Must fix / Suggested / Nice to have)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failure-counter.json — the run log (a machine file, written by failure-counter.py)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failed-validation-NN.md — a failure description, if the validation stopped for a non-fixable reason"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/training-accept.json — the training acceptance, if an item stayed open after the round limit"
  - "On PASS: tasks.md status: <status:done>"
prev: as-quick-flow
subagents:
  - "agents/as-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/validate-gate-check.py — the entry (statuses, the categories of the validation) and the gates of the round (tasks, review, round block, RUN1)"
  - "scripts/round-log.py — opening/closing the `## <sec:round> N` block + the round-NN folder"
  - "scripts/run-tests.py — running the tests from the project-level table of conventions.md (--table-source conventions --only …)"
  - "scripts/plugin-run.py — the plugin instances of the three validation anchors (before_validate, validate_scan, after_validate)"
  - "scripts/failure-counter.py — run log"
  - "scripts/failed-validation.py — the number and the closing of the failure description"
  - "scripts/write-scope-check.py — the write-scope gate around the fix (VD3a)"
  - "scripts/contract-guard.py — the contract-integrity gate after the fix (VD3a)"
  - "scripts/training-accept.py — the training acceptance after the round limit"
  - "scripts/training-round.py — the round runner of the training validation (run · close · fix-begin · fix-end · accept)"
shared:
  - "shared/training-stop-accept.md"
  - "shared/review-checklist.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/subagent-missing.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/training-validate-loop.md"
---
# Quick-flow validation and code review (training version: at most two rounds, one fix)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the validation runs in minutes and shows everything on the way — tests, Sonar and the other plugins, code review, self-fixing, artefacts, Testmo —, but it runs **at most two rounds**, and after the second it goes on with open items too (training acceptance). It must not be used in a real project: a red warning at the top of the cycle files says so.

This is the validation of the simplified (quick-flow) cycles: the sibling of `07` (`/as-validate`), from the same shared parts. **How it differs from `07`:** the plan is `spec-plan.md`; the tests come from the project-level table of `conventions.md`, filtered to the validation categories of `spec-plan.md`; there is no DoD gate, test review or test report gate; the PASS writes `tasks.md` to `<status:done>`; the receiver of the failure description is the quick-flow.

---


<!-- INCLUDE:shared/list-format.md -->

## Training mode — the differences from the full validation

| What | In training mode |
|---|---|
| The number of rounds | **at most two**: round 1 is full, round 2 is a quick round after the one fix; there is no confirming full round (see "The training validation") |
| The steps of the round | **one call** of `training-round.py run`: quick tests → the `validate_scan` anchor → the diff of the review → heavy tests (**in every round**, even after a failed quick step) (the tasks gate at the closing); then **one** `as-reviewer`, and `training-round.py close` |
| Skipped | **3/b. trial deploy** and **3/c. dev deploy** — in the step table with a `skipped — training mode` row (the script writes it) |
| Failure | **one fix**: only for the `<status:must_fix>` items, with a light fixer and the two gates (VD3a); after round 2 the open items stay by a **training acceptance**, and the cycle goes on; a stop only for a non-fixable reason (environment, configuration) |
| The included shared text | where it mentions a confirming round, three fix attempts, fixing a `<status:suggested>` item, a drift, or a script call that `training-round.py` makes, that does **not** hold in training mode — this table and "The training validation" are the stronger |

## Input

The input of the prompt is the folder of the quick-flow cycle (`specs/cycle-NN_quick-flow_<cycle-name>`; for those started before the marking `specs/cycle-NN-<cycle-name>`). The validation needs `spec-plan.md` and `tasks.md` from this folder, and `conventions.md` in the project root.

The caller may give two parameters: `round-folder: pr-validate` (the PR round) or `round-folder: dev-test` (the PR-less end of the cycle, after a failure of the dev test) — without it **always** `validate`; and `may-fix: no` — then there is no fix loop: after a failed round 1 the stopping branch comes.

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on. If there is a `plan.md` in the folder, the cycle belongs to the full flow: STOP, the right command is `/as-validate`.

0.a **Re-validation after incorporating a failure description.** If the input names a failure description, **check mechanically** that it is in an incorporated state:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - the named description is in the list → all right; it is not → **STOP**, and ask what the situation is.
   - **The trace:** the first `training-round.py run` gets the `--revalidation <folder>/failed-validation-NN.md` switch.

1. **`conventions.md` existence check:** read `conventions.md` in the project root. If it does not exist, STOP — go back to phase `00`.

2. **Working tree check (only with VCS):** run `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **In the PR round (`round-folder: pr-validate`) the version bump of the merge branch is expected to be uncommitted**: do not list it and do not ask.

3. **Prerequisite gate — with a script:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → the validation can start. Among the `·` lines the line of the **validation categories** is the `--only` values of the tests.
   - **`exit 1`** → by the printed ✗ points: `tasks.md` is not `<status:ready_for_validate>` → back to Phase 3 of `/as-quick-flow`; `spec-plan.md` is not `<status:ready_for_tasks>` / `<status:done>` → back to Phase 1; there is no `**<field:f_validation_categories>:**` field → to be added in Phase 1 of `/as-quick-flow`; a `${…}` variable is set nowhere → **stop before the round**, and name the variable.
   - **The `PRODUCT-CHANGE` and the `QUICK-CATEGORY` line:** `no` + `yes` → **support-code round** (`training-round.py run --type support`, only the quick tests, then `training-round.py close`; green → PASS, red → the stopping branch); in every other case the full round.

3.c **HTTPS everywhere — a warning.** If `conventions.md` has `<field:f_https_everywhere>: yes`: `python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --http-only` — the output is a warning: one line into the first round block of the report.

4. **Runnability gate (PH2) — BEFORE the round:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/round-01
   ```

   `exit 1` → in the printed cell there is not a command: fix the cell in the table of `conventions.md` (only the command stays), and run it again. `✗ PS1` → the validation does not start — the row or the exception is added by the deploy section of `/as-project-setup`.

<!-- INCLUDE:shared/python-cmd.md -->

---

## What you have to do

Check that the implementation of the cycle is complete, correct **and passed the review** — **in at most two rounds**. The validation is based on **four** sources:

1. **`spec-plan.md` — the goal, the technical sketch and the test strategy**: does the implementation do what the spec-plan describes?
2. **`spec-plan.md` — `<field:f_validation_categories>`**: does every listed test category run and pass?
3. **`tasks.md`**: is every task in `[x]` state?
4. **The `as-reviewer` subagent — code review**: is there an open `<status:must_fix>` item left in the diff of the cycle?

**Your role is a deterministic checker up to PASS, and an orchestrator on FAIL** — by the training loop: a green round → `PASS`; a failed round → fixing agent(s), the two gates, a new quick round; after round 2 a training acceptance. You do not do the fix yourself, `as-implement-fixer` and `as-review-fixer` do. See "The training validation".

---

## The parameters of the calling skill

The shared text speaks with the names of the full flow — in this skill the substitutions below hold.

| Parameter | Its value in this skill |
|---|---|
| the round folder (`<val-folder>`) — from the caller | `validate` (the default); `pr-validate` **only** if the caller gives it explicitly; `dev-test` **only** at the call of the PR-less end of the cycle: the round starts from the evidence of the dev-test failure (with a `DT-NN` identifier, as `<status:must_fix>` items) — the training loop fixes these too; the status write of the PASS is left out |
| may it fix | **yes** (the default) — by the training validation, one fix; with `may-fix: no` there is no fix |
| the plan file (`<plan-file>`) | `spec-plan.md` — where the shared text mentions `spec.md`, the <sec:definition_of_done> or the <sec:testing_strategy> section of the plan, here the goal, the technical sketch and the test strategy of `spec-plan.md` stand; there is no `DoD-NN` identifier |
| the source of the tests | the `## <sec:cv_test_execution>` table of `conventions.md`, filtered to the categories of `<field:f_validation_categories>` — by "The tests in this skill"; there is **no** `as-test-runner` fallback |
| the round coverage (RUN1) | every category of `<field:f_validation_categories>` appears in the `results.json` of the round |
| the receiver of the failure description | the quick-flow: `<field:f_fv_phase>` = `quick-flow: tasks.md`, the entry command `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/failed-validation-NN.md`; environment → no phase, a human decides |
| the status write of the PASS | `tasks.md` → `<status:done>`; the status of `spec-plan.md` does not change |
| the trial deploy and the dev deploy | **do not run** (training mode) |
| the DoD gate, `as-test-reviewer`, the test report gate | none |
| the command of the validation | `/as-validate-quick-flow` — where the shared text mentions `/as-validate` or `07-validate` |
| the phase-closing commit | with the message format of the git section of `conventions.md` (see "Phase-closing commit") |

## An interrupted run

If the last round of the report is still `in progress` (the run was interrupted): close it with `round-log.py close <report> --result INTERRUPTED --timestamp "<YYYY-MM-DD HH:MM>"`, then start the next round with `training-round.py run` (`--type full` if no fix ran yet, otherwise `--type quick`).

---

## Context loading rules

> **🔴 Basic principle: if there is a script for it, do not read a file.** The raw test log, the reports of the plugins and `git diff` **must never get into the main context**.

- Read `spec-plan.md` — here it is the spec and the plan in one.
- Read `tasks.md`.
- **Read the review of the round (`round-01/code-review.md`) only if it ran** — and even then only the identifier and the first sentence of the items.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## The tests in this skill — the project-level table, for the listed categories

The entry gate prints the validation categories of `spec-plan.md`: give them to `training-round.py run` as `--flow quick-flow --category <category> …` — the script runs the `gyors` ones as the quick tests and the `nehez` ones as the heavy tests, from the table of `conventions.md`. If the value of the field is `none`: no `--category` — the test steps are skipped, the plugins and the review run the same way. You do not touch `conventions.md`.

**Calling `as-reviewer` (contract substitution).** Beyond the input of the shared step 2/b, say in the call: *"quick-flow cycle: instead of `plan.md` and `spec.md`, `spec-plan.md` (technical sketch + test strategy) is the plan and the spec; there is no `DoD-NN`."*

---

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

<!-- INCLUDE:shared/training-validate-loop.md -->

---

## Stop — only for a non-fixable reason, with a failure description

At an environment error, missing configuration or a failure with `may-fix: no`, the validation stops. **The validation does not set a status on `spec-plan.md` and `tasks.md`.**

**What to do, in order:**
1. **The end state of the report:** `round-log.py close` with the result of the round (FAIL) and the `--final "FAIL (stopped)"` switch.
2. **The logging:** the `STOP` call of `failure-counter.py`.
3. **The failure description:** the next free number: `python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN_quick-flow_<cycle-name> --folder <val-folder>`. `<field:f_fv_phase>` is `quick-flow: tasks.md` (a code failure), or `none — a human decides` (environment); the *Why it stopped* section says the non-fixable reason. Then: `python3 <platform-scripts-mappa>/failed-validation.py check <the path of the description>`. The template:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

**The question of the closing — after step 3:**

<!-- INCLUDE:shared/training-stop-accept.md -->

**On a yes steps 4–6 go like this:** step 4 is unchanged; before it the statuses: `spec-plan.md` and `tasks.md` → `<status:done>` (left out in the `dev-test` round folder); the commit of step 5 is the PASS path — `phase-commit.py --phase validate-quick-flow` (with a non-default round folder `--folder <val-folder>`), without `--result stop` and `--failure-description`: the closing gate lets it through with the record; instead of step 6 the closing message of the PASS, with one sentence about the stop and the link of the failure description.

4. **The `after_validate` anchor on the stopping branch:** `plugin-run.py --point after_validate --stopped --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/round-NN`.
5. **A single closing commit — mandatory** (see "Phase-closing commit"), with the failure description:

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase validate-quick-flow --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<the message per conventions.md>" --result stop --failure-description specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md
   ```

6. **Signalling the stop:** with the header `[VALIDATE · <the reason of the stop> · training mode]`: what happened, the path of the failure description, and the continuation: `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-folder>/failed-validation-NN.md` (at an environment error, after fixing the error, `/as-validate-quick-flow` again). At the end of the answer a clickable link to the failure description and to `validation-report.md`.

---

### Phase-closing commit

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **The validation is not done because the status switched, but because the status switch is COMMITTED.** The closing commit happens once, **on both branches** (PASS and stop).

1. **No-VCS gate:** if according to `conventions.md` there is no version control, step 3 runs without a commit.
2. **The status:** at PASS `tasks.md` → `<status:done>` + closing the failure descriptions; at a stop the failure description (the status stays `<status:ready_for_validate>`).
3. **The commit — one call:** `phase-commit.py --phase validate-quick-flow --message "<the message per conventions.md — the validation of the quick-flow>"` (at a stop in the `--result stop` form above), with the commit format of the git section of `conventions.md`. The script first runs the closing gate; `exit 1` → it stopped without a commit, the output with the recommendation: fix it, and call it again (at most 2 attempts).

You do **not** ask for a confirmation before the commit. **Phase boundary:** with printing the identifier of the commit the validation ends.

> **Stopping rule — BEFORE the commit, mandatory:**
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md \
>   --require-review
> ```
> `exit 1` → **STOP**, complete the missing round block, and commit only after that. *(On the stopping branch `--require-review` may be left out.)*

---

## Status handling

> **The PASS is automatic, because it is based on deterministic checks.** A confirmation of the user is NOT needed.

### PASS

A green round (full, quick or support-code) — every test of the listed categories passed (with evidence, in the `results.json` of the round), every task is `[x]`, every plugin of `validate_scan` is `PASS` or `SKIPPED` (an instance skipped by the User's decision after `on_fatal: ask` with a `⚠` line), and **the code review ran, without an open `<status:must_fix>`** —, **or the training acceptance** after the round limit (`training-round.py accept`).

Steps:
1. **The round is closed:** by `training-round.py close` (a green round — the report, the run log and, after a quick round, the training record are ready) or by `training-round.py accept` (the training acceptance).
2. **Close the failure descriptions** (if there is an unclosed `failed-validation-NN.md`):
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN_quick-flow_<cycle-name> \
     --folder <val-mappa> --round N --timestamp "2026-08-10 11:40"
   ```
3. **The status:** `tasks.md` → `<status:done>`; you do not touch `spec-plan.md`.
3.b **The `after_validate` anchor:** `plugin-run.py --point after_validate --round-dir <the folder of the round>` — `exit 2` → **no PASS**: the stopping branch.
4. **A single closing commit — mandatory**, by the *Phase-closing commit*.
<!-- INCLUDE:lang/validate-quick-flow.md#zaro-uzenet -->
   > **Place the direct, clickable link of `validation-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.
