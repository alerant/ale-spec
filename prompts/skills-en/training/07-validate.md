---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — the validation report (at most two rounds: step table, Findings, DoD); in the PR round under the pr-validate/ given by the caller"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/code-review.md — the review of the round (Must fix / Suggested / Nice to have)"
  - "specs/cycle-NN-<name>/test-report/validate/training-accept.json — the training acceptance, if an item stayed open after the round limit"
  - "specs/cycle-NN-<name>/test-report/validate/failure-counter.json — the run log (a machine file, written by failure-counter.py)"
  - "specs/cycle-NN-<name>/test-report/validate/failed-validation-NN.md — a failure description, if the validation stopped for a non-fixable reason"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/ — the report artefacts mandatory by the `## <sec:cv_test_reporting>` table of conventions.md (TR3 gate)"
  - "On PASS (or a training acceptance): spec.md / plan.md / tasks.md status: <status:done>"
prev: as-implement
next: as-doc-sync
subagents:
  - "agents/as-test-runner.md"
  - "agents/as-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/round-log.py — opening/closing the `## <sec:round> N` block + the round-NN folder (VD9, TR5)"
  - "scripts/run-tests.py — running the tests from the machine table of the plan, with machine counts (TR1/TR2)"
  - "scripts/plugin-run.py — the plugin instances of the three validation anchors (before_validate, validate_scan, after_validate)"
  - "scripts/dod-check.py — DoD ↔ evidence join (DI1)"
  - "scripts/test-substance-check.py — vacuous test body (TB1) and selector existence (TB2)"
  - "scripts/validate-gate-check.py — status/task/DoD/IP1/review/round-block/CK1/RUN1/SK1/RL1/RL2 collecting gate"
  - "scripts/report-gate-check.py — TR3 report gate"
  - "scripts/failure-counter.py — run log"
  - "scripts/failed-validation.py — the number and the closing of the failure description"
  - "scripts/drift-check.py — the gate of a pending drift"
  - "scripts/write-scope-check.py — the write-scope gate around the fix (VD3a)"
  - "scripts/contract-guard.py — the contract-integrity gate after the fix (VD3a)"
  - "scripts/training-accept.py — the training acceptance after the round limit"
  - "scripts/training-round.py — the round runner of the training validation (run · close · fix-begin · fix-end · accept)"
shared:
  - "shared/training-stop-accept.md"
  - "shared/targeted-reading.md"
  - "shared/review-checklist.md"
  - "shared/input-from-prev.md"
  - "shared/phase-commit.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/subagent-missing.md"
  - "shared/drift.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/training-validate-loop.md"
---
# 07 — Validation and code review (training version: at most two rounds, one fix)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the validation runs in minutes and shows everything on the way — tests, Sonar and the other plugins, code review, self-fixing, artefacts, Testmo —, but it runs **at most two rounds**, and after the second it goes on with open items too (training acceptance). It must not be used in a real project: a red warning at the top of the cycle files says so.

We are developing software with spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 7 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tests + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Training mode — the differences from the full validation

| What | In training mode |
|---|---|
| The number of rounds | **at most two**: round 1 is full, round 2 is a quick round after the one fix; there is no confirming full round (see "The training validation") |
| The steps of the round | **one call** of `training-round.py run`: quick tests → the `validate_scan` anchor → the diff of the review → heavy tests (**in every round**, even after a failed quick step) → the DoD, test-substance and report gate (TR3); then **one** `as-reviewer`, and `training-round.py close` |
| Skipped | **3/b. trial deploy** and **3/c. dev deploy** — in the step table with a `skipped — training mode` row (the script writes it); **the test review** (`as-test-reviewer`) does not run |
| Failure | **one fix**: only for the `<status:must_fix>` items, with a light fixer and the two gates (VD3a); after round 2 the open items stay by a **training acceptance**, and the cycle goes on; a stop only for a non-fixable reason (environment, configuration) |
| The included shared text | where it mentions a confirming round, three fix attempts, fixing a `<status:suggested>` item, a drift, or a script call that `training-round.py` makes, that does **not** hold in training mode — this table and "The training validation" are the stronger |

## Input

The input of the prompt is the folder of the cycle (e.g. `specs/cycle-NN-<cycle-name>`).

The caller may give two parameters: `round-folder: pr-validate` (the PR round) or `round-folder: dev-test` (the PR-less end of the cycle, after a failure of the dev test) — without it **always** `validate`; and `may-fix: no` — then there is no fix loop: after a failed round 1 the stopping branch comes.

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

0.a **Re-validation after incorporating a failure description.** If the input names a failure description (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md`), **check mechanically** that it is in an incorporated state:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - the named description is in the list → all right;
   - it is not in the list → **STOP**, and ask: the incorporation did not finish, or the description is already closed.
   - **The trace:** the first `training-round.py run` gets the `--revalidation <folder>/failed-validation-NN.md` switch.

1. **`conventions.md` existence check:** read `conventions.md` in the project root. If it does not exist, STOP — go back to phase `00`.

2. **Working tree check (only with VCS):** run `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **In the PR round (`round-folder: pr-validate`) the version bump of the merge branch is expectedly uncommitted** (`VERSION`, the files of the sync command of the project, `version-bump.json`): do not list it and do not ask.

3. **Prerequisite gate — with a script:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → the validation can start.
   - **`exit 1`** → by the printed ✗ points: `tasks.md` is not `<status:ready_for_validate>` → back to `06`; the status of `plan.md` / `spec.md` is not acceptable → report it; a `${…}` variable is set nowhere → **stop before the round**, and name the variable (`.alespec-secrets/<file>` or an env var); the diff of the cycle touches the deployment, but the plan does not say so → you open no round, the user decides (in training mode no drift starts).
   - The `·` lines are INFOs.
   - **The `PRODUCT-CHANGE` and the `QUICK-CATEGORY` line:** `no` + `yes` → **support-code round** (`training-round.py run --type support`, only the quick tests, then `training-round.py close`; green → PASS, red → the stopping branch); in every other case the full round.

4. **Selector gate (TB2) — at the START of the round:**

   ```bash
   python3 <platform-scripts-mappa>/test-substance-check.py \
     specs/cycle-NN-<cycle-name> --selectors-only
   ```

   `exit 1` → fix the command in `tasks.md` to the actual test name (a mechanical fix), **or** — if the test was not made — back to `06`.

5. **Runnability gate (PH2) — BEFORE the round:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md --lint
   ```

   `exit 1` → in the printed cell there is not a command: fix the cell (only the command stays), and run it again. `✗ PS1` → the round does not start: a failure description with `06`.

---

## What you have to do

Check that the implementation of the cycle is complete, correct **and passed the review** — **in at most two rounds**. The validation is based on **four** sources:

1. **`spec.md` — <sec:definition_of_done>**: is every point met?
2. **`plan.md` — <sec:testing_strategy>**: does every prescribed test run and pass?
3. **`tasks.md`**: is every task in `[x]` state?
4. **The `as-reviewer` subagent — code review (RV1)**: is there an open `<status:must_fix>` item left in the diff of the cycle?

**Your role is a deterministic checker up to PASS, and an orchestrator on FAIL** — by the training loop: a green round → `PASS`; a failed round → fixing agent(s), the two gates, a new quick round; after round 2 a training acceptance. You do not do the fix yourself, `as-implement-fixer` and `as-review-fixer` do. See "The training validation".

## The parameters of the calling skill

The shared sections below refer to the round folder, the plan file, the source of the tests and the status write of the PASS — the value of this table holds.

| Parameter | Its value in this skill |
|---|---|
| the round folder (`<val-folder>`) — from the caller | `validate` (the default); `pr-validate` **only** if the caller gives it explicitly; `dev-test` **only** at the call of the PR-less end of the cycle: then the round starts from the evidence of the dev-test failure (the failed items of the `results.json` of `test-report/dev-test/`, with a `DT-NN` identifier, as `<status:must_fix>` items) — the training loop fixes these too; the status write of the PASS is left out (the cycle is already `<status:done>`) |
| may it fix | **yes** (the default) — by the training validation, one fix; with `may-fix: no` there is no fix |
| the plan file (`<plan-file>`) | `plan.md` |
| the source of the tests | the machine-readable run table of `plan.md` (`run-tests.py`) |
| the receiving phases of the failure description | `06` (code) · `08` (generated documentation) · `none — a human decides` (a decision at the level of the spec / `DoD`, an environment error) |
| the status write of the PASS | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` |
| the DoD gate (`dod-check.py`) and `as-test-reviewer` | the DoD gate: yes · `as-test-reviewer`: **no** (training mode) |
| the trial deploy and the dev deploy | **do not run** (training mode) |

## An interrupted run

If the last round of the report is still `in progress` (the run was interrupted): close it with `round-log.py close <report> --result INTERRUPTED --timestamp "<YYYY-MM-DD HH:MM>"`, then start the next round with `training-round.py run` (`--type full` if no fix ran yet, otherwise `--type quick`).

---

## Context loading rules

> **🔴 Basic principle (VD11/b): if there is a script for it, do not read a file.** The raw test log, the reports of the plugins and `git diff` **must never get into the main context**.

- Read the <sec:definition_of_done> section of `spec.md`.
- **Do NOT read `plan.md` into the main context (VD11)** — a targeted `grep` yes.
- Read `tasks.md`.
- **Read the review of the round (`round-01/code-review.md`) only if it ran** — and even then only the identifier and the first sentence of the items.
- **Read `validate-input-from-prev.md` if it exists**, and take the relevant items into account in the review call; close every `[ ]` item (`→ taken into account: …` / `→ rejected: …`).

<!-- INCLUDE:shared/subagent-missing.md -->

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

<!-- INCLUDE:shared/training-validate-loop.md -->

---

## Stop — only for a non-fixable reason, with a failure description

At an environment error, missing configuration or a failure with `may-fix: no`, the validation stops. **The validation does not set a status on the design documents.**

**The receiving phase** (the `<field:f_fv_phase>` field of the failure description, with a reason): the code is wrong → `06`; the generated documentation → `08`; a decision at the level of the spec / `DoD`, an environment error, a regression of another cycle → `none — a human decides`.

**What to do, in order:**
1. **The end state of the report:** `round-log.py close` with the result of the round (FAIL) and the `--final "FAIL (stopped)"` switch (if the round is already closed: `round-log.py final … --final "FAIL (stopped)"`).
2. **The logging:** `failure-counter.py specs/<cycle> --folder <val-folder> --result STOP --timestamp "<YYYY-MM-DD HH:MM>" --details "<the reason of the stop>"` (at an environment error a `--result ENV` call before it).
3. **The failure description:** the next free number:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-folder>
   ```

   The `path:` line of the output is the path of the file. The text is for a reader who does not know the cycle: full sentences, `file:line`, a relative link to the file of the evidence, without a rule code; the *Why it stopped* section says the non-fixable reason. Then the gate: `python3 <platform-scripts-mappa>/failed-validation.py check <the path of the description>`. The template:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

**The question of the closing — after step 3:**

<!-- INCLUDE:shared/training-stop-accept.md -->

**On a yes steps 4–6 go like this:** step 4 is unchanged; before it the statuses: `spec.md`, `plan.md` and `tasks.md` → `<status:done>` (left out in the `dev-test` round folder); the commit of step 5 is the PASS path — `phase-commit.py --phase 07` (with a non-default round folder `--folder <val-folder>`), without `--result stop`: the closing gate lets it through with the record; instead of step 6 the closing message of the PASS, with one sentence about the stop and the link of the failure description.

4. **The `after_validate` anchor on the stopping branch:** `plugin-run.py --point after_validate --stopped --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN` — once, before the closing commit.
5. **A single closing commit — mandatory**, with the failure description and the evidence of the round, by the `phase-commit.py --result stop` call of the message below.
6. **Signalling the stop to the user**, with this header: `[VALIDATE · <the reason of the stop> · training mode]`, by the message below:
<!-- INCLUDE:lang/07-validate.md#megallas-folytatas-uzenet -->

---

<!-- INCLUDE:shared/phase-commit.md -->

In the block above the value of `<PHASE-TAG>` in this phase is: **`07-validate`**. Step 2 (status write) at PASS is `spec.md`/`plan.md`/`tasks.md` → `<status:done>` and closing the failure descriptions; at a stop the failure description — the status of the design documents does not change. You do **not** ask for a confirmation before the commit.

> **Stopping rule (PC1):** if the round closed, but the phase-closing commit is missing (`git log -1 --oneline` does not show the `cycle-NN: 07-validate` commit), **STOP** — commit first.
>
> **Stopping rule (VD9-guard) — BEFORE the commit, mandatory:**
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN-<cycle-name> --folder <val-folder> --stage close --conventions conventions.md \
>   --require-review
> ```
> `exit 1` → **STOP**, complete the missing round block from the evidence, and commit only after that. *(On the stopping branch `--require-review` may be left out.)*

---

## Status handling

> **The PASS is automatic, because it is based on deterministic checks.** A confirmation of the user is NOT needed.

### PASS

A green round (full, quick or support-code) — every test passed (with evidence — TR1/TR2), every point of the DoD is met (apart from the `[outside the cycle: <who verifies>]` points: `dod-check.py` asks no evidence for them), every task is `[x]`, every plugin of `validate_scan` is `PASS` or `SKIPPED` (an instance skipped by the User's decision after `on_fatal: ask` with a `⚠` line), the test report gate (TR3) is `exit 0`, `test-substance-check.py` is `exit 0`, and **the code review ran, without an open `<status:must_fix>` (RV1)** —, **or the training acceptance** after the round limit (`training-round.py accept`: without its record the closing gate does not let it through).

Steps:
1. **The round is closed:** by `training-round.py close` (a green round — the report, the run log and, after a quick round, the training record are ready) or by `training-round.py accept` (the training acceptance).
2. **Close the failure descriptions** (if there is an unclosed `failed-validation-NN.md` under `test-report/<val-folder>/`):
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder <val-folder> --round N --timestamp "2026-08-10 11:40"
   ```
3. **The statuses:** `spec.md`, `plan.md` and `tasks.md` → `<status:done>` (left out in the `dev-test` round folder).
3.b **The `after_validate` anchor:** `plugin-run.py --point after_validate --round-dir <the folder of the round>` — `exit 0` → move on; `exit 2` → **no PASS**: the stopping branch.
4. **A single closing commit — mandatory**: done by the `phase-commit.py --phase 07` call of the closing message (with a non-default round folder `--folder <val-folder>`). The script first runs the closing gate.
<!-- INCLUDE:lang/07-validate.md#zaro-uzenet -->
   > **Place the direct, clickable link of `validation-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.
