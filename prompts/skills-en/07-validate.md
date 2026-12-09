---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — the complete validation report (one chapter per round: the step table, the Findings, the DoD), append-only; in the PR round under the pr-validate/ given by the caller"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/code-review.md — the review of the round (Must fix / Suggested / Nice to have), a separate file per round"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/test-review.md — the test review at the end of the green full round (as-test-reviewer)"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/validate-task.md — the fix worklist (only after a failed round)"
  - "specs/cycle-NN-<name>/test-report/validate/failure-counter.json — the failure counter (a machine file, written by failure-counter.py)"
  - "specs/cycle-NN-<name>/test-report/validate/failed-validation-NN.md — a failure description, if the validation waits for a human"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/ — in a separate folder per round, the report artifacts mandated by the `## <sec:cv_test_reporting>` table of conventions.md (the TR3 gate)"
  - "On PASS: spec.md / plan.md / tasks.md status: <status:done>"
prev: as-implement
next: as-doc-sync
subagents:
  - "agents/as-test-runner.md"
  - "agents/as-reviewer.md"
  - "agents/as-test-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/round-log.py — opening/closing the `## <sec:round> N` block + the round-NN folder (VD9, TR5)"
  - "scripts/run-tests.py — running the tests from the machine-readable table of the plan, with machine counts (TR1/TR2)"
  - "scripts/plugin-run.py — the plugin instances of the three validation anchors (before_validate, validate_scan, after_validate)"
  - "scripts/dod-check.py — the DoD ↔ evidence join (DI1)"
  - "scripts/test-substance-check.py — the vacuous test-body (TB1) and selector-existence (TB2) gate"
  - "scripts/validate-gate-check.py — the status/task/DoD/IP1/review/round-block/CK1/RUN1/SK1/RL1/RL2 collective gate"
  - "scripts/contract-guard.py — the VD3a contract integrity gate"
  - "scripts/report-gate-check.py — the TR3 report gate"
  - "scripts/failure-counter.py — the run log and the stop: at most three fix attempts (VD4)"
  - "scripts/write-scope-check.py — the write scope of the fix (validation mode: a snapshot + a comparison)"
  - "scripts/failed-validation.py — the number and the closing of the failure description"
  - "scripts/drift-check.py — the gate of a pending drift and the check of the incorporation"
shared:
  - "shared/targeted-reading.md"
  - "shared/review-checklist.md"
  - "shared/input-from-prev.md"
  - "shared/phase-commit.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/validate-loop.md"
  - "shared/subagent-missing.md"
  - "shared/drift.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
---
# 07 — Validation and code review
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable subunit of the complete implementation.

This is **phase 7 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tests + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Input

The input of the prompt is the folder of the cycle (e.g. `specs/cycle-NN-<cycle-name>`). You find the files needed for the validation (`spec.md`, `plan.md`, `tasks.md`) in this folder.

The caller may give two parameters in the input (see "The parameters of the calling skill"): `round-folder: pr-validate` (the PR round) or `round-folder: dev-test` (the fix loop of the PR-less end of the cycle, after a failure of the dev test) — the round folder; without it **always** `validate`, so a manual `/as-validate` call never ends up in the folder of the PR round — and `may-fix: no` — without it the loop may fix. There is no other parameter: the validation is the same on the developer's machine and in the PR round.

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

0.a **A re-validation after incorporating a failure description.** If the input names a failure description (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md` — the closing message of `06` gives it like this when it closed by incorporating a failure description), this validation runs after the error was incorporated. **Check by machine** that the description is in the incorporated state:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - the named description is in the list → fine; if the description names a drift, the drift gate above (`drift-check.py`) has already checked its build-in;
   - it is not in the list (`<status:fv_open>` or `<status:fv_closed>`) → **STOP**, and ask: the incorporation did not finish (the receiving phase did not write the `<status:fv_incorporated>` status), or the description is already closed.
   - **If the command names no failure description**, run the same for the `dev-test` and the `validate` folder too: if it finds an `<status:fv_incorporated>` description, proceed the same way, and say in one sentence that the command did not name it.
   - **The trace:** when the first round is opened, `round-log.py open` gets the `--revalidation <folder>/failed-validation-NN.md` (and if there was one, the `--revalidation-drift drift-NN`) flag — this way the header of the report and the first sentence of the verdict of the first round record why the validation runs again. This validation does not close the description: the description in `dev-test/` is closed by the cycle end with the green dev test (after the PASS `08` comes, then `09`), the one in `validate/` by the next green round.

1. **`conventions.md` existence check:** read `conventions.md` in the root of the project. If it does not exist, STOP — they should return to phase `00`.

2. **Working-tree check (only with VCS):** run `git status --short`. (In a No-VCS project it is skipped.)
   - **First look at the status of `tasks.md`.** If it bears a `[validate-loop]` marker, an earlier loop was interrupted: the uncommitted changes in the folder of the cycle (the DoD ticks of `spec.md`, the marker of `tasks.md`, `test-report/` with the worklists of the rounds) are the **own, not yet committed state of the loop** (VD8 — there is no intermediate commit during the loop). In that case **do not offer them for a commit** and do not ask — say in one line that you are continuing an interrupted loop, and go to point 4 of "Handling an interrupted run".
   - Otherwise: <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **In the PR round (`round-folder: pr-validate`) the version bump of the merge branch is expected to be uncommitted** (`VERSION`, the files of the project's sync command, `version-bump.json`): do not list it and do not ask — continue; and in a non-interactive run (the CI) you never ask here: any other uncommitted change is recorded in the report and the run continues.

3. **The prerequisite gate — with a script, not by reading files.** The three statuses, the `[validate-loop]` marker and the open `validate-input-from-prev.md` items all come out of a single call:

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → the validation can go.
   - **`exit 1`** → according to the ✗ points printed:
     - **the status of `tasks.md` is not `<status:ready_for_validate>`** (in the PR round, with `round-folder: pr-validate`, `<status:done>` without a `[validate-loop]` marker is **also acceptable**: the local validation has already passed, and the PR round re-validates the merged code; with the `validate` folder, the `<status:done>` of a validated cycle is accepted if there is no green full round after bringing in the main branch, or code changed since — the gate measures this with the decision of `pr-round.py fresh`, and when the synchronisation is missing it prints the synchronisation command) → the implementation is not closed yet: report it, and return to phase `06`;
     - **the status of `plan.md` / `spec.md` is not acceptable** (acceptable: `plan.md` → `<status:ready_for_tasks>` or `<status:done>`; `spec.md` → `<status:ready_for_plan>` or `<status:done>`) → if either is reset to `<status:draft>`, tell the user: a decision was made in an earlier phase that requires a sync.
     - **a `${…}` variable is set nowhere** (a validation row of the machine-readable table references it, but it is neither in the environment nor in the `.alespec-secrets/` folder) → **stop before the round**, and name the variable to the user: it has to be set in `.alespec-secrets/<file>` (`NAME=value`) or as an env var. This is a missing piece of the environment, not the failure of the category — you open no round and start no fixer.
     - **the diff of the cycle affects the deployment, but the plan does not state it** (a changed file falls on a `files` pattern of the `## <sec:cv_deploy_conditions>` table of `conventions.md`, the **<field:f_deploy_affected>** field of the plan is not `yes`) → the plan is incomplete in content: you open no round, the drift path comes (see "Drift in the validation" — the output gives the exact commands); the drift writes the deployment subsection of the plan, and, if the project asks for it, the two fields of the dev deploy.
     - **the cycle affects the deployment, but the plan does not decide on the trial** (the **<field:f_deploy_affected>** field of the plan is `yes`, the **<field:f_deploy_trial>** field is missing — an older plan) → you open no round, the drift path comes: the drift asks the User (with the question of `03a`: what changes, what would run, recommending `yes`), and writes the decision into the deployment subsection of the plan; there is no silent default. In the `dev-test` and the `pr-validate` folder this point does not apply (there the plan has already passed, respectively the fact decides).
   - `<status:done>` is **normal** for both of them if we came back here after `08-doc-sync` (or the doc-sync re-run before the cycle-closing merge branch).
   - The `·` lines of the script are INFO (the marker of an interrupted loop, open `input-from-prev` items) — process these, but they do not stop you.
   - **The `PRODUCT-CHANGE` and `QUICK-CATEGORY` lines — the kind of the round.** The entry prints whether the cycle has a product change (`PRODUCT-CHANGE: yes|no — <reason>`; by the `## <sec:cv_support_code>` table of `conventions.md`), and next to `no`, whether there is a runnable quick category (`QUICK-CATEGORY: yes|no — <reason>`). **`no` + `yes` → a support-code round:** every round of the phase is `round-log.py open --type support`, and only the fast tests run (step 1, `--type gyors`); the static layer, the code review, the heavy tests, the trial deploy, the dev deploy (the confirmation of point 6 too), the DoD, tasks and report gates and the review of the tests are left out — with a `<status:skipped> — no product change` line in the step table; green → PASS (`failure-counter.py … --result PASS --round-type support`), red → the usual fix loop, then a support-code round again. **`no` + `no`** → the full round runs, and the first line of the step table states: the cycle would be a support-code cycle, but there is no runnable quick category. **`yes`** → the full round. The decision belongs to the line of the entry — not to the exit code of `run-tests.py`, and not to your own judgement.

4. **Selector gate (TB2) — at the START of the round.** An orphaned `[CHECK]` selector (`06` renamed a test function, the task's command still carries the old name) should surface at the **start** of the round, not at the end:

   ```bash
   python3 <platform-scripts-mappa>/test-substance-check.py \
     specs/cycle-NN-<cycle-name> --selectors-only
   ```

   - **`exit 0`** → carry on;
   - **`exit 1`** → `tasks.md` and the code have **drifted apart**: the `[CHECK]` commands listed would fail on execution, with no judgment involved. Fix the `tasks.md` command to the actual test name (this is not a substantive change, it does not violate `VD3`), **or** — if the test was never written at all — back to `06`: the `[RED]`/`[GREEN]` task is not done.

   `--selectors-only` deliberately runs **only** `TB2`: the `TB1` vacuous check makes sense at closing time (the A/2 + B block), when the tests are already written.

5. **Runnability gate (PH2) — every row of the machine-readable table, BEFORE the round.** The runner issues a cell as a shell command; a cell extended with an explanation would fail the category even though the test would be green:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md --lint
   ```

   - **`exit 0`** → you can go on;
   - **`exit 1`** → the cell in the printed row and column holds something other than a command: this is a **mechanical** error — fix the cell (only the command stays; the explanation goes outside the table), leave the other columns of the row alone, and run it again. The `G3`–`G5` lines (`·`) are suggestions, they do not stop you.
   - **`✗ PS1`** → the deploy section is `ready`, but the table has no `package-smoke` row, and `conventions.md` states no exception either: this is **not** a cell error, but a content gap of the test plan — the round does not start; the failure description (`failed-validation.py next`) proposes `06` (`06` opens a drift by its own rule to add the row), or the user states the exception in the deploy section (`package-smoke: none — <who, when, why>`). With the `no` trial decision of a cycle that affects the deployment (**<field:f_deploy_trial>**: `no`) `PS1` does not signal for this cycle.

6. **Confirming the dev deploy — once, at the start of the run.** If the cycle affects the deployment, and the project asks for a dev deploy during validation, step 3/c of the full round deploys onto the shared dev environment. Whether it will, the script tells, without a deploy:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md \
     --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-01 \
     --dev-deploy --dry-run
   ```

   - **`DEV-DEPLOY: <ui:mk_dd_yes>`** (and the `<val-folder>` is not `dev-test`) → ask for the confirmation **once**, now, and **wait for an explicit answer** — the deploy overwrites a shared environment:
     <!-- INCLUDE:lang/07-validate.md#dev-deploy-megerosites -->
     The confirmation holds until the end of the run: in the rounds of the loop step 3/c deploys again without a question. **No** → the validation does not start: say so, and give the way to fill it in (`/as-project-setup deploy`).
   - **`DEV-DEPLOY: <ui:mk_dd_skip> — <reason>`** → you do not ask; step 3/c writes the reason of the skip into the step table of the round.
   - In the `dev-test` round folder (the fix loop of the end of the cycle) you do not ask: the confirmation of the end of the cycle covers the rounds of the loop too.

---

## An early check of repeated failures

**Before you run anything:** if `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/failure-counter.json` exists, query the state of the counter with the **read-only** mode of the script — **do not read/parse it by hand** (from the entries of closed validations a false alarm is born):

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> --status
```

The `--status` prints the entry of the **last** run, and the number of fix attempts of the current validation (`N/3`) — always the current state: a green full round or a stop closes the validation, after that the counter starts from zero. If the number of fix attempts is already `3/3`, or an item has already failed twice, this is a **warning signal, not a stopping point**: write into your answer in one line that *"Attention: [Failed Item] has already failed [N] times — if it fails now as well, the loop stops and I write a failure description."*, then **continue** the validation (this is NOT a question, do NOT wait for an answer). The actual stopping is always decided by the **exit code** of the logging run (see "Logging and the stop"), not by this preliminary look.

---

## What you have to do

Check that the implementation of the cycle is complete, correct **and has passed the review**. The validation is based on **five** sources:

1. **`spec.md` — <sec:definition_of_done>**: is every item fulfilled?
2. **`plan.md` — <sec:testing_strategy>**: does every prescribed test run and pass?
3. **`tasks.md`**: is every task in `[x]` status?
4. **The `as-reviewer` subagent — the code review (RV1)**: did any open `<status:must_fix>` item remain in the diff of the cycle?
5. **The `as-test-reviewer` subagent — the test review**: at the end of the green full round, do the tests meet `test-conventions.md`, the spec and the plan?

**Your role is a deterministic checker until a PASS, and an orchestrator in case of a FAIL.** If the validation finds a FAIL — be it a test/plugin item/DoD, or a review or test-review item —, you do **not** simply hand control back to the user ("run 06 again"), but **conduct a self-healing loop** (a fixer agent → the write-scope and the contract integrity gate → a re-validation), until there is a PASS — **for at most three fix attempts, on one shared counter**; in a non-fixable case you stop at once, and write a **failure description** for the receiving phase. The fixing is not done by you: according to the `fixer:` field of the item — for a test, DoD and plugin item the `as-implement-fixer` (in the PR round the `as-review-fixer` for a plugin item too), for a review or test-review item the `as-review-fixer` subagent (both = the Fix mode of 06), from the worklist in the round folder. See "The self-healing loop (the orchestrator loop)".

> **Why one phase (RV1)?** A review fix **may break a test**, therefore after the fix everything has to be tested again anyway — this used to be the own "re-validate" branch of `09`, repeating the whole machinery of 07. In one loop, the review is simply **step 2 of the full round** (half of the static layer, next to the plugins of the `validate_scan` anchor): it only runs if the fast tests are green, and its findings go into the same log, with the same stopping limits. This way `09` is only the merge.

---

> **The cost principle (VD10/VD11/VD12):** the phase is about the **evidence**, the **acceptance criteria** and the **code quality**. It is not documentation (that is `08`), not the merge (that is `09`), and it does not run everything in every round (see "Round types" — the review also only runs in a full round, after green tests). If something is not needed for the PASS/FAIL decision, it does not belong into this phase.

---

## The parameters of the calling skill

Part of the sections below (the round handling, the validation steps, the self-healing loop) is text shared by several validating skills: where it refers to the round folder, the plan file, the source of the tests, the receiving phases of the failure description or the status write of the PASS, the value in this table applies.

| Parameter | Its value in this skill |
|---|---|
| the round folder (`<val-folder>`) — from the caller | `validate` (the default: `test-report/validate/`); `pr-validate` **only** if the caller gives it explicitly in the input (`round-folder: pr-validate` — the PR round); `dev-test` **only** at the call of the PR-less end of the cycle (`round-folder: dev-test` — after a failure of the dev test): then **the first round starts from the evidence of the dev test failure** — the failed items of the `results.json` of `test-report/dev-test/`, the error of the health check or the deploy with `diagnostics.log` — they go among the findings of the round with a `DT-NN` identifier, as `<status:must_fix>` items (the round is a FAIL after its own steps too, while a `DT-NN` is open); after the fix the green of the full confirmation round closes them, the real confirmation is the dev deploy of the full round (3/c: with the bumped version it deploys onto the dev environment and runs the dev test, always next to a `ready` deploy; every deploy of it opens a new attempt block in `dev-test-report.md`, and writes the result into the root of the folder too — after the green loop the end of the cycle does not deploy again); the *What failed* section of the loop's failure description refers to the last attempt block of the dev test report (`test-report/dev-test/dev-test-report.md`), it does not repeat the counts; the status write of the PASS is left out (the cycle is already `<status:done>`) |
| may it fix — from the caller | yes (the default); with `may-fix: no` the round runs up to the diagnosis, and at a failure it stops with a failure description, without a fix |
| the plan file (`<plan-file>`) | `plan.md` |
| the source of the tests | the machine-readable run table of `plan.md` (`run-tests.py`) |
| the receiving phases of the failure description | `06` (code: the fix did not converge, or a **code-level** decision is needed) · `08` (generated documentation) · `drift-NN` (a decision at the level of the spec / `DoD` — the route of the drift, locally too); an error of the plan and the spec is a mechanical fix or a drift (VD3b), the validation does not send anyone back to a design phase; the validation itself does not set a status |
| the route of a content change (`drift`) | a drift, according to the drift rules — see "Drift in the validation" |
| the status write of the PASS | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` (see "Status handling → PASS") |
| the DoD gate (`dod-check.py`) and `as-test-reviewer` | yes |
| the version of the trial deploy and the dev deploy (`<trial-version>`) | empty — the script gives the cycle tag (`<VERSION>-cycle-NN-<short commit>`); in the fix loop of the end of the cycle (`round-folder: dev-test`) `--version <the bumped version>` |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Context loading rules

> **🔴 The basic principle (VD11/b): if there is a script for it, do not read a file.** For the deterministic questions of the phase (statuses, open tasks/DoD ticks, round blocks, report artifacts, the verdict of the plugin anchors, the diff of the protected paths, test counts) there **is a script for all of them** — their output is your input, not the content of the files. The raw test log, the plugins' reports and the `git diff` should **never** get into the main context, unless a gate explicitly directs you there.

- Read the `spec.md` <sec:definition_of_done> section.
- **Do NOT read `plan.md` into the main context (VD11).** The cycle-specific runtime source of truth is the input of the `as-test-runner` subagent — it reads the `<sec:testing_strategy>` / `<sec:regression_impact>` / `<sec:e2e_infrastructure>` sections of the plan, not you. The input of the main agent is the **report of the runner**. Two exceptions, both **targeted** (`Grep`, not a full read):
  - checking a plan deficiency (TR4): `grep -n "<the keyword the runner missed>" specs/cycle-NN-<cycle-name>/plan.md` — you only look at the context of the hit;
  - reading out the `<sec:regression_impact>` table for the closing round, if the runner did not return it.
  _Why: `plan.md` is several hundred lines, and in the main context it is resent in every further round — this is one of the largest, completely needless token costs of this phase._
- Read `tasks.md`.
- **Read the review of the round (`test-report/<val-folder>/round-NN/code-review.md`) and the test review (`round-NN/test-review.md`) only if they have already run in this round** — and even then only the identifier and the first sentence of the items, for the table of the round (`round-log.py close --finding`) and for the worklist. The full item text is the input of the `as-review-fixer`, not yours.
- **Read `validate-input-from-prev.md`, if it exists** — see the "Handover between phases" section.
- Do not read the whole source code — only what is needed for a concrete check.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## Handover between phases (`*-input-from-prev.md`) — IP1

**What you READ:** if `specs/cycle-NN-<cycle-name>/validate-input-from-prev.md` exists, read it **before starting** the validation. It contains the runtime prerequisites and operational notes that came to light in phase 03/04 (e.g. "a VPN is needed before starting the stack", "this test can only be run after the seed step", "the port conflicts with the developer stack"). These typically **prevent** a test failure if you take them into account — therefore process them **before** starting the `as-test-runner`, and **hand the relevant items over in the input of the subagent**.

Close every `[ ]` item: either you took it into account during the validation (`→ taken into account: <how>`), or it is explicitly dropped with a justification (`→ rejected: <why>`). **Guard:** if the file does not exist, that is not an error — continue.

**What you MAY WRITE INTO:** nothing — 07 is the **end** of the chain. If a lasting piece of knowledge comes to light during the validation that will be needed in the **following cycles** as well, it does not belong here: it belongs into `specs/test-conventions.md`, owned by `08-doc-sync` (TC3 — suggest the promotion there, do not write it yourself). What is, however, a detailed item meant for the spec of the **next cycle** (the validation revealed a field list, an error case matrix, a verbatim constraint of the user), goes to the end of the `spec-input-for-upcoming.md` of your own cycle, with a one-line pointer into the roadmap (rule 8 of IP1); a short item that fits into one sentence, or one meant for a later cycle, goes into the roadmap (rule 5 of IP1). The fixing agents do not write this file.

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

### 4. The DoD, tasks and report gate checks

#### A. Checking the <sec:definition_of_done> — **with a script first** (`dod-check.py`)

If the DoD items of `spec.md` name their **evidence** (`· _evidence:_ \`<test name>\`` / `\`cmd: <command>\`` / `\`manual: <what>\``), the evaluation is a **join** with the run results of the round — not a judgement:

```bash
python3 <platform-scripts-mappa>/dod-check.py \
  specs/cycle-NN-<cycle-name> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN --apply
```

- **`exit 0`** → every DoD item is provably ✓ (with the `--apply` the script also ticked them off in `spec.md`);
- **`exit 1`** → there is a ✗ — the printed `DoD-NN` identifiers go verbatim into the `--failed-item` values of `failure-counter.py`;
- **`exit 3`** → there is a `?` (an item without evidence or a `manual:` one) — **only for these** is your own judgement needed: give them a ✓/✗ with a one-sentence justification. The absence of the evidence is at the same time a **spec quality signal** towards 02/05 — note it in the report of the round, but do not qualify the round as a FAIL because of it;
- **`exit 2`** → the DoD items have no `DoD-NN` identifier → add them in `spec.md` (see below), and run it again. **You also get `exit 2` if the `--round-dir` points under the `test-runs/` tree:** that is the place of the out-of-cycle, convenience run of `/as-run-tests`, and the result produced there is **NOT cycle evidence** — there is no `DoD-NN`/`TS-NN` join, no round number, so neither the TR7 freshness nor the RUN1 round coverage is interpretable for it. Cycle evidence has to be produced by **this round**, into the `test-report/<phase>/round-NN/` folder of the cycle. The same ban applies to the `--report-subdir` value of `report-gate-check.py`.

**Always reference the items by their `DoD-NN` identifier** (DI1) — in the report, in the log and on the worklist alike.

**An item outside the cycle** (`[outside the cycle: <who verifies>]` in the line of the spec item) can only be proven after the merge or the deploy: `dod-check.py` asks for no evidence for it, writes an "outside the cycle" row into the report, with who verifies it, and the closing gate does not expect it ticked. Give it no verdict and do not tick it — the round's report carries this row; the closing message of `09` (without a PR), or of `09a` / `09c`, lists who verifies it.

> **⚠ Run without the `--apply`**, you have to mark every fulfilled (`✓`) item with `[x]` in the appropriate line of `spec.md` — do not wait for the end of the whole validation. (This modifies `spec.md` without a commit; during the loop this is correct — the commit happens once, at the end of the loop, VD8.)

> **🔴 The item name for a DoD failure:** the value of `--failed-item` of `failure-counter.py` should be **exactly the `DoD-NN` identifier** (e.g. `--failed-item "DoD-03"`), never the paraphrased text of the item. The counter builds on a literal name match: with text phrased differently in every round, the stopping limit would silently never take effect. **If the DoD items of `spec.md` have no `DoD-NN` identifier** (an older cycle), **add them in `spec.md` first** (consecutively, in the existing order), and only log afterwards — adding them is not a content change, it does not violate VD3.

#### A/2 + B. The other gates in a single call (`validate-gate-check.py`)

Open tasks, open DoD ticks, the unclosed items of `validate-input-from-prev.md` (IP1), an open `<status:must_fix>` in the "<sec:round_findings>" table of the round (RV1), the match of the round block ↔ the `round-NN/` folder (the VD9 guard, TR5), the verbatim, per-task execution of the `[CHECK]` commands (CK1), the failure evidence of the `[RED]` tasks in `check-log.md` (RED1), the round coverage (RUN1), the skip evidence (SK1), the scope of the REST log (RL1) and the scope label ↔ evidence join (RL2) — all of them are regex questions, with a single call:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → every gate examined is in order;
- **`exit 1`** → sort out the ✗ points printed (an open task in `tasks.md` → a failed item of the round, it goes onto the worklist; an open `[ ]` item in the `input-from-prev` → close it with a justification; a missing round block → `round-log.py`);
- **`exit 2`** → a non-existent cycle folder (a mistyped path).

> **🔴 `RL1` — the CONTENT of the `remote/` folder is the evidence, not its path.** The REST logs go into per-test subfolders (`<round folder>/<category>/rest-logs/<local|remote>/<test-name>/`), and the folder is picked by the test's OWN marking, not by the address called — so the path on its own proves nothing. What the gate looks at is whether the logs under `remote/` really contain a non-local address: a `remote/` folder left empty or containing only `127.0.0.1` is a **failure**, because the "remote" run was a local run. The exception is a **declared** port-forward: if the address stands in a `remote` row of the `Environments and endpoints` table (`| remote | keycloak (port-forward → …) | \`http://127.0.0.1:8080\` | … |`), the gate exempts it. It measures the other direction too: a `local/` folder whose EVERY logged address is remote is a failure as well. **The fix is never rewriting the log or renaming the folder (VD3)** — either the test really did not reach the deployed component (then that is the defect), or the port-forward is not declared (then add it to the table).
>
> **🔴 `RL2` — the label is INTENT, the log is EVIDENCE.** Every test function of a `TS-NN` scenario marked `[remote]` needs a `rest-logs/remote/<test-name>/` log in this round. If there is none, the test either did not run or generated no traffic — neither proves that the DEPLOYED component works. Exemption: a `SCOPE-EXEMPT: <test> — <reason>` line in the `## <sec:notes>` section of `check-log.md` (e.g. "no VPN in this round") — **not without a reason**.
>
> **An old cycle must not fail:** if there is no `local/`/`remote/` level in the round folder, the convention is not in use — the two checks are skipped with a `·` line, they do not fail the round.

The `--require-review` is needed for the run **before the PASS**: there the last closed round has to be a full round, its review (`<val-folder>/round-NN/code-review.md`) has to exist, and no open `<status:must_fix>` may remain; the `--require-test-review` requires the test review (`round-NN/test-review.md`) the same way. In earlier rounds (when the review did not even start, or the round is a FAIL) leave it out — then an open `<status:must_fix>` is only an informational line.

**Test-substance gate (TB1) — a standalone command, in the same stage:**

```bash
python3 <platform-scripts-mappa>/test-substance-check.py specs/cycle-NN-<cycle-name>
```

- **`exit 0`** → there is no empty shell in the test files listed in the plan's `TA1` data sheets;
- **`exit 1`** → the round is a **FAIL**, and the failure type is a **test error** → the item goes onto the worklist, the `as-implement-fixer` fixes it. **The `VD3` guard applies here too:** fixing a vacuous test means **writing** the test — not switching the check off, not removing the file from the plan's data sheets, and not "adding" an assertion that is trivially true.

> **🔴 A `CK1` failure is not a fault of the log (VD3).** If the gate reports that a log row's `Task` cell carries a range, or that the logged command does not contain the task's test selector, **rewriting the log after the fact is not a fix** — the `[CHECK]`s must be **re-run one by one**, verbatim, as `tasks.md` writes them, and the new runs logged. A merged run also hides the case where the `tasks.md` selector references a test function that no longer exists. If the framework genuinely cannot filter down to a single case, that is a `CK-DEVIATION: <task> — <reason>` line in the `## <sec:notes>` section of `check-log.md` — **not without a justification**.

> **🔴 A green `[RED]` cannot be fixed by rewriting the log (RED1/VD3).** If the gate reports that a `[RED]` task has no failing (`✗`) run, the missing evidence is **not** supplied by a log row written in after the fact: the test has to be written so that it **actually fails** without the implementation (an `assert True` shell physically cannot be red — which is why this is the strongest, judgment-free signal). In that case the `[RED]` task is **not done** → a failed item of the round: it goes onto the worklist (writing the test), the `as-implement-fixer` fixes it. The only exception is a `RED-EXEMPT: <task> — <reason>` line (a regression task updating an existing test that is rightly green) — this falls under the `VD3` anti-test-fraud guard.

> **What is left to you (IP1):** if an `input-from-prev` item **caused an error** during the validation (e.g. a test failed because of a missing prerequisite), that is a FAIL — to be fixed according to the usual loop, not to be settled by dropping it. The script only sees whether it is open; whether you *took it into account* or *dropped it* is written in by you.

#### B/2. The gate of the mandatory test reports (TR3 — deterministic)

The report artifacts declared in the `## <sec:cv_test_reporting>` table of `conventions.md` have to be there **in the folder of the current round**. Do **not check this by eye** — run the gate, handing over the round folder:

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/<val-folder>/round-NN
```

> **🔴 The gate only runs in a full round (TR5/VD10).** In a quick round not every test category runs deliberately, so the complete report table **cannot even be fulfilled** — the gate then **is left out**, and it appears in the step table of the `## <sec:round> N` as a "skipped — quick round" line. This is not a loosening: a PASS can only be given from a full round anyway (VD10/1), and there the `exit 0` of the gate is a **mandatory** condition. It does not run in a support-code round either (no product change, only the fast tests): "<status:skipped> — no product change".
>
> _(Earlier the gate ran in every round, but on fixed file names — in that case the quick round found the artifact left over from the PREVIOUS round, and gave a false green. The folder per round eliminates this, which is why the rule by round type is needed.)_

- **`exit 0`** → the gate is ✓ (or the project explicitly does not generate a report, or the examined phase is not a report phase — TR6). Write the result into the report of the round.
- **The gate also measures the layout of `test-report/` (TR5/c):** a foreign folder under `test-report/` is `exit 1` — this is not a missing report but a broken path base. The gate names the folder and the reason; delete it and re-run the failing step with the correct base (0/a). You do not start a fixer for this either.
- **`exit 1`** → a missing or empty artifact. **The round cannot be closed as a PASS**, but this is **not a code bug**, therefore you do **not start a fixer**: producing the report is the business of the `as-test-runner`.
  1. Call the `as-test-runner` again **explicitly to produce the missing report(s)**, with the command given in the table, and ask it to put the artifact **into the folder of the current round** (hand over the concrete path).
  2. Run the gate again. If it fails the second time as well → **the loop stops** (VD5, the 2nd non-fixable case): the failure description and the console message: *"The [artifact] report did not come into existence even after two attempts with the `<command>` command."*, together with the output of the script.
- **`exit 2`** → the `## <sec:cv_test_reporting>` section of `conventions.md` is missing or unfilled (a placeholder remained). This is a **project configuration deficiency**, not a test error: **STOP + human** (the branch of the stop, VD5, with a failure description), and ask for the section to be added with the content according to the `00-project-setup` (category / tool / command / artifact, or an explicit `**<field:f_report_required>:** no` + a justification). Do not invent the command yourself, and **do not rewrite `conventions.md`** — that is a joint decision of phase 00 and the user; in the failure description and to the user, with `test-report` in place of `<section>`: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->

> The gate runs **in every full round**, not only in the last one — and since every round works into its own folder, the report of the failed rounds is kept as well: it can be opened afterwards, what exactly failed in round 2. The artifacts of the quick rounds (the report of the fast tests) are kept the same way in their own folder, only the gate does not require them.

> **What is deliberately NOT here (VD12):** the sync of the **component READMEs** and of the generated documentation is the business of `08-doc-sync` (its explicit output, with its own DS22 gate). The examination of the **code comments / JSDoc** for becoming outdated, however, **does belong here**: that is done by the `as-reviewer` agent of step 2, which reads through the diff anyway. **You yourself (the orchestrator) still do not read through the modified files** — reading the diff is the business of the subagent, you evaluate its report.

#### C. The test review — the `as-test-reviewer` subagent (only at the end of the green full round)

> **When it runs:** **only in a full round, and only if every other step of the round is green** (the fast tests, the static layer, the heavy tests, the DoD, the tasks and the report gate). In a quick round it does not run, because the tests may still change there; in a failed full round neither, because the fix brings a new confirmation round anyway. So after every fix that touched a test, it runs again at the end of the next green full round.

1. **Start the `as-test-reviewer` subagent**, handing over to it: the path of the diff file of the round (`…/round-NN/review-input/review.diff` — written by the `review-diff.py` of step 2, without the files of the framework) with the request to look only at the part of the test files, `specs/test-conventions.md`, `spec.md`, `plan.md`, the `results.json` of the round, and **the path of the output:** `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/test-review.md`. If there was a test change in the loop (a `REVIEW` verdict of the contract integrity gate), hand over from the lines of the "<sec:round_fix>" of the round also what and why the fix changed.
2. **The boundary with the existing checks:** the two test points of the `as-reviewer` (do the tests cover the new logic, is there no empty test body) and `test-substance-check.py` stay where they are — the `as-test-reviewer` looks at what is nowhere else: comparing the tests with `test-conventions.md`, the spec and the plan.
3. **Evaluate the report:** the `<field:f_review_state>` of the header is `<status:review_running>` → unfinished, the round cannot be closed with it (as with the review). The items of the `## <status:must_fix>` section (`TMF-NN`) **turn the round into a FAIL**: they go into the table of the round (`round-log.py close --finding`), into the counter as `--failed-item`, and on the worklist the `as-review-fixer` fixes them — this is one fix attempt on the shared counter. A `<status:suggested>` / `<status:nice_to_have>` item (`TSG-NN` / `TNH-NN`) does not block, you decide about its fate the same way as for the items of the review.
4. **If the subagent cannot be run:** the same rule as for the `as-reviewer` (a platform limit → the stop; a one-off error → one retry). A fallback in the main agent only at the request of the user, marked in the header of the report.

<!-- INCLUDE:shared/validate-loop.md#loop-logging-limits -->

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/validate-loop.md#loop-core -->

<!-- INCLUDE:shared/phase-commit.md -->

In the block above, the value of `<PHASE-TAG>` in this phase is: **`07-validate`**. Step 2 (writing the status) here means arranging the status/marker according to the rule of the given closing branch (at a PASS `spec.md`/`plan.md`/`tasks.md` → `<status:done>` + the marker off + closing the failure descriptions; at a stop the failure description + the marker off — the status of the design documents does not change). You do **not** ask for a confirmation before the commit.

> **The stopping rule (PC1):** if the loop closed (on any branch) but the phase-closing commit is missing (a VCS project, `git log -1 --oneline` does not show the `cycle-NN: 07-validate` commit; the `renumber` commit does not close the phase), **STOP** — commit first, and only close the phase and give the next step / the stopping message afterwards.
>
> **The stopping rule (the VD9 guard) — BEFORE the commit, mandatory:** in `validation-report.md` every logged round has its own chapter. Check it deterministically:
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN-<cycle-name> --folder <val-folder> --stage close --conventions conventions.md \
>   --require-review --require-test-review
> ```
> If the script gives `exit 1` (there is no `## <sec:round> N` block, there are fewer closed round blocks than the rounds logged by the failure counter, a `round-NN/` folder is missing, the test review is missing, or an open item remained), **STOP** — the mandatory output of the phase is missing or incomplete. Add the missing block(s) from the evidence available (the artifacts of the round folders + the runs of the counter), and only commit afterwards. This holds on the PASS and the stop branch alike. *(On the branch of the stop the `--require-review` and the `--require-test-review` may be omitted — there the round is not green.)*

### "Where we are" in the stopping messages (LC2)

In the stopping messages towards the user (the stop — VD5 —, and the configuration STOP + human cases; this is the **only** user contact of the loop, see VD7) show where the loop stands: the stuck element and the reason of the stop, referencing the state of the failure counter (`failure-counter.py … --status`):

```
<!-- INCLUDE:lang/07-validate.md#LC2-megallas-prefix -->
```

At the end of your answer you must place a direct, clickable link to `validation-report.md`.

## Drift in the validation

The validation carries a **content** error of the plan and the spec through as a drift (point VD3b of the self-healing loop) — you fix a mechanical error without asking. The course of a drift in the validation:

1. **The limit:** `python3 <platform-scripts-mappa>/failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-folder> --can-open-drift` — `exit 3` → a fourth drift would be needed, the cycle does not converge: the stop (VD5), with the reason in the failure description.
2. **Writing the drift:** with the next free number (`drift-check.py … --next`) the file opening the chain, `<field:f_drift_created_by>`: `07-validate` (in the PR round `pr-validate`), with the evidence of the round in the justification; one line into the "<sec:round_fix>" subsection of the round. **In the PR round it ends here:** the stop branch comes (VD5), for a human decision.
3. **Stopping until the approval:** you put the drift before the user (what changes, why, is there a `DoD` weakening), and wait for the decision. The `[validate-loop]` marker stays. On a rejection the drift becomes `<status:drift_rejected>`, and the loop goes on with the remaining items, or — if the error can only be solved with the drift — it stops (VD5).
4. **The incorporation in order:** spec → plan → tasks; every part after the user's approval, and after every incorporation `drift-check.py specs/cycle-NN-<cycle-name> --stage after-apply`.
5. **The tasks of the drift:** the `## drift-NN` section of `tasks.md` is done by `as-implement-fixer` — its input is the tasks of the drift section (see the Fix mode of 06); you do not go back to `06`.
6. **The counter restarts:** `failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-folder> --result DRIFT --drift drift-NN --timestamp "<YYYY-MM-DD HH:MM>"`, and a **full round** comes, until the validation succeeds.

After an interruption the start drift gate lists your drift (`exit 1`): this is not a stop — in the `<status:drift_pending>` state you ask for the approval, in the `<status:drift_approved>` state you finish the incorporation without asking.

<!-- INCLUDE:shared/drift.md#drift-rules -->

---

## Status handling

> **The PASS is automatic, because it is based on deterministic checks (tests + the plugins of `validate_scan` + DoD). A user confirmation is NOT needed — do not ask for a confirmation before switching to `<status:done>` status. The result can be checked afterwards in `validation-report.md` (VD9: one chapter per round, with the step table and the "<sec:round_findings>" table).**

### PASS

Every test passed (with evidence — TR1/TR2), every item of the DoD is fulfilled (apart from the items outside the cycle), every task is `[x]`, every plugin of `validate_scan` is `PASS` or `SKIPPED` (the report states the reason of a `SKIPPED` and the absence of a bound instance; an instance skipped by the User's decision — after `on_fatal: ask` — in a `⚠` line), the `after_validate` anchor did not stop, **the test report gate (TR3) is `exit 0`**, **the code review and the test review ran, and there is no open `<status:must_fix>` in the "<sec:round_findings>" table of the round (RV1)**, and the two gates (VD3a) were clean after every fix.

> **🔴 The source of the PASS can only be a full round (VD10/1).** If the last round was **quick** (only the fast tests ran), part of the conditions above cannot even be measured — in that case there is **no PASS**: start a full confirming round, and decide from its result. The check: `— <status:round_type_full>` stands in the header of the `## <sec:round> N` block to be closed, and the heavy test, the `validate_scan` anchor **and the code review that ran** appear in the step table. **The exception is the support-code round** (after the `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` lines of the entry): a green support-code round is a PASS — `— <status:round_type_support>` in the header, the lines of the fast tests and of the skipped steps in the step table; the closing gate measures again, and if a product change came meanwhile, the support-code round is not valid.

What to do:
1. **Close the `## <sec:round> N` block of the round** in `validation-report.md` according to **step 5** (if the block does not exist — because 0/b was left out —, **add it now**, from the evidence of the round), and update the header + the `## <sec:closing_summary>` section (VD9), then log: `failure-counter.py ... --result PASS --round-type full --timestamp "..."` (in a support-code round `--round-type support`) (without a `--failed-item`). This closes the validation in the counter.
2. **Close the failure descriptions:** if there is a not yet closed `failed-validation-NN.md` under `test-report/<val-folder>/`, this green full round is the evidence that the described failures are gone — the closing is written by the script:
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder <val-folder> --round N --timestamp "2026-08-10 11:40"
   ```
   It only closes the descriptions of this folder; the description of another check (the PR round, the dev test) is closed by the next green run of that check.
3. **Take the `[validate-loop]` marker off** (if the loop ran): the status of `tasks.md` switches to `<status:done>` — without a marker. Update the status of `plan.md` and `spec.md` to `<status:done>` as well. The worklists of the rounds stay in the round folders (a trace is kept of what was fixed in the loop).
3.b **The `after_validate` anchor** (see "The end of the validation — the `after_validate` anchor"): `plugin-run.py --point after_validate --round-dir <the folder of the green full round>` — `exit 0` → on; `exit 2` → **no PASS**: the stop branch (VD5), the anchor has already run.
4. **One single closing commit** (there was no interim commit during the loop — VD8), per the procedure of the *Phase-closing commit* section — **mandatory**: done by the `phase-commit.py --phase 07` call of the closing message (with a non-default round folder, `--folder <round-folder>`). The script **runs the closing gate first** (`validate-gate-check.py … --stage close`): with a red gate it does not commit — the round has to be run along its steps, not closed by hand. Then it takes the folder of the cycle and the tracked files **modified** by the fixes of the loop (`git add -u`); a new file **created** by a fix (a test, a helper) you give by name: `--add <file>` (the work lists of the rounds name them). In a commit without the fixes the validated and the committed code would differ.
<!-- INCLUDE:lang/07-validate.md#zaro-uzenet -->
   > **Place the direct, clickable link of `validation-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`: the script's output is the end of the answer, nothing after it.

<!-- INCLUDE:shared/validate-loop.md#loop-fail-escalation -->