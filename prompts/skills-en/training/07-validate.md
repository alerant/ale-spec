---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — the validation report (one round: step table, Findings, DoD); in the PR round under the pr-validate/ given by the caller"
  - "specs/cycle-NN-<name>/test-report/validate/round-01/code-review.md — the review of the round (Must fix / Suggested / Nice to have)"
  - "specs/cycle-NN-<name>/test-report/validate/failure-counter.json — the run log (a machine file, written by failure-counter.py)"
  - "specs/cycle-NN-<name>/test-report/validate/failed-validation-NN.md — a failure description, if the round failed"
  - "specs/cycle-NN-<name>/test-report/validate/round-01/ — the report artefacts mandatory by the `## <sec:cv_test_reporting>` table of conventions.md (TR3 gate)"
  - "On PASS: spec.md / plan.md / tasks.md status: <status:done>"
prev: as-implement
next: as-doc-sync
subagents:
  - "agents/as-test-runner.md"
  - "agents/as-reviewer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/round-log.py — opening/closing the `## <sec:round> N` block + the round-NN folder (VD9, TR5)"
  - "scripts/run-tests.py — running the tests from the machine table of the plan, with machine counts (TR1/TR2)"
  - "scripts/plugin-run.py — the plugin instances of the three points of the validation (before_validate, validate_scan, after_validate)"
  - "scripts/dod-check.py — DoD ↔ evidence join (DI1)"
  - "scripts/test-substance-check.py — vacuous test body (TB1) and selector existence (TB2)"
  - "scripts/validate-gate-check.py — status/task/DoD/IP1/review/round-block/CK1/RUN1/SK1/RL1/RL2 collecting gate"
  - "scripts/report-gate-check.py — TR3 report gate"
  - "scripts/failure-counter.py — run log"
  - "scripts/failed-validation.py — the number and the closing of the failure description"
  - "scripts/drift-check.py — the gate of a pending drift"
shared:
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
---
# 07 — Validation and code review (training version: one round, without a fix)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the validation runs in minutes, so it is shorter than the production version — **one full round**, without a fix loop. It must not be used in a real project: a red warning at the top of the cycle files says so.

We are developing software with spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 7 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tests + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Training mode — the differences from the full validation

| What | In training mode |
|---|---|
| The number of rounds | **exactly one full round** (`round-log.py open --type full`); there is no quick round and no confirming round |
| The steps of the round | 1. quick tests → 2. the `validate_scan` point + **one** `as-reviewer` → 3. heavy tests (**every** `<status:phase_validate>` category of the machine table of the plan) → 3/d. the signal of the gates of `08` → 4. the DoD, tasks and report gate (TR3) + `test-substance-check.py` |
| Skipped | **3/b. trial deploy** and **3/c. dev deploy** — in the step table with a `skipped — training mode` row (see below); **the test review** (`as-test-reviewer`) does not run |
| Failure | **no fix**: the round is `FAIL`, and the stopping branch comes — a failure description for the receiving phase (as in the full version with `may-fix: no`) |
| The included shared text | where it mentions a fix loop, a fix attempt, a quick round, a confirming round, a fixing agent or a drift, that does **not** hold in training mode — this table is the stronger |

## Input

The input of the prompt is the folder of the cycle (e.g. `specs/cycle-NN-<cycle-name>`).

The caller may give two parameters: `round-folder: pr-validate` (the PR round) or `round-folder: dev-test` (the PR-less end of the cycle, after a failure of the dev test) — without it **always** `validate`; and `may-fix: no` — in training mode this is the default, the parameter changes nothing.

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

0.a **Re-validation after incorporating a failure description.** If the input names a failure description (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md`), **check mechanically** that it is in an incorporated state:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - the named description is in the list → all right;
   - it is not in the list → **STOP**, and ask: the incorporation did not finish, or the description is already closed.
   - **The trace:** when opening the round, `round-log.py open` gets the `--revalidation <folder>/failed-validation-NN.md` switch.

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
   - **The `PRODUCT-CHANGE` and the `QUICK-CATEGORY` line:** `no` + `yes` → **support-code round** (`round-log.py open --type support`, only the quick tests; green → PASS, red → the stopping branch); in every other case the full round.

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

Check that the implementation of the cycle is complete, correct **and passed the review** — **in a single full round**. The validation is based on **four** sources:

1. **`spec.md` — <sec:definition_of_done>**: is every point met?
2. **`plan.md` — <sec:testing_strategy>**: does every prescribed test run and pass?
3. **`tasks.md`**: is every task in `[x]` state?
4. **The `as-reviewer` subagent — code review (RV1)**: is there an open `<status:must_fix>` item left in the diff of the cycle?

**Your role is a deterministic checker.** A green round → `PASS`. A failed round → **you do not fix, and you start no fixing agent either**: the round is `FAIL`, you write a failure description for the receiving phase, and the phase stops (see "Failure — a failure description, without a fix").

## The parameters of the calling skill

The shared sections below refer to the round folder, the plan file, the source of the tests and the status write of the PASS — the value of this table holds.

| Parameter | Its value in this skill |
|---|---|
| the round folder (`<val-folder>`) — from the caller | `validate` (the default); `pr-validate` **only** if the caller gives it explicitly; `dev-test` **only** at the call of the PR-less end of the cycle: then the round starts from the evidence of the dev-test failure (the failed items of the `results.json` of `test-report/dev-test/`, with a `DT-NN` identifier, as `<status:must_fix>` items) — in training mode these items **do not close**: the round is `FAIL`, the failure description goes into the `test-report/dev-test/` folder, and the manual return route of the end of the cycle (failure description → receiving phase) comes; the status write of the PASS is left out |
| may it fix | **no** — in training mode the round runs up to the diagnosis, and at a failure it stops with a failure description, without a fix |
| the plan file (`<plan-file>`) | `plan.md` |
| the source of the tests | the machine-readable run table of `plan.md` (`run-tests.py`) |
| the receiving phases of the failure description | `06` (code) · `08` (generated documentation) · `none — a human decides` (a decision at the level of the spec / `DoD`, an environment error) |
| the status write of the PASS | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` |
| the DoD gate (`dod-check.py`) and `as-test-reviewer` | the DoD gate: yes · `as-test-reviewer`: **no** (training mode) |
| the trial deploy and the dev deploy | **do not run** (training mode) |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Context loading rules

> **🔴 Basic principle (VD11/b): if there is a script for it, do not read a file.** The raw test log, the reports of the plugins and `git diff` **must never get into the main context**.

- Read the <sec:definition_of_done> section of `spec.md`.
- **Do NOT read `plan.md` into the main context (VD11)** — a targeted `grep` yes.
- Read `tasks.md`.
- **Read the review of the round (`round-01/code-review.md`) only if it ran** — and even then only the identifier and the first sentence of the items.
- **Read `validate-input-from-prev.md` if it exists**, and hand the relevant items over to `as-test-runner`; close every `[ ]` item (`→ taken into account: …` / `→ rejected: …`).

<!-- INCLUDE:shared/subagent-missing.md -->

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

### 3/b and 3/c in training mode — skipped

The trial deploy and the dev deploy **do not run** in training mode (the `run-tests.py --sandbox` and `--dev-deploy` call is left out, the description of 3/b and 3/c above does not hold in this skill). Both go into the step table of the round with the reason of the skip, in the form of a category exemption, so that the round coverage gate (RUN1) sees it too:

```bash
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-folder>/validation-report.md \
  --skip-category "sandbox|skipped — training mode" \
  --skip-category "dev-deploy|skipped — training mode"
```

The `package-smoke` row runs in training mode too — with the `no` decision of a cycle that affects the deployment (the **<field:f_deploy_trial>** field of the plan) it is skipped just as in the full variant (as step 3 describes), and its exempting row is the same: `--skip-category "package-smoke|the plan's decision: <field:f_deploy_trial>: no — <reason>"`.

### 4. The DoD, tasks and report gate checks

#### A. Checking the <sec:definition_of_done> — **with a script first** (`dod-check.py`)

```bash
python3 <platform-scripts-mappa>/dod-check.py \
  specs/cycle-NN-<cycle-name> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN --apply
```

- **`exit 0`** → every DoD point is proven ✓ (the `--apply` ticked them too);
- **`exit 1`** → there is a ✗ — the printed `DoD-NN` identifiers are the failed items of the round;
- **`exit 3`** → there is a `?` — **only for these** is your own judgement needed (✓/✗ with a one-sentence reason);
- **`exit 2`** → the DoD points have no `DoD-NN` identifier → add them in `spec.md` (in sequence), and run it again.

**Always refer to the points by their `DoD-NN` identifier** (DI1).

#### A/2 + B. The other gates in a single call (`validate-gate-check.py`)

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → every examined gate is all right;
- **`exit 1`** → the printed ✗ points are failed items of the round (an open task, an open DoD tick, `CK1`, `RED1`, `RUN1`, `SK1`, `RL1`, `RL2`); close an open `input-from-prev` item with a reason; a missing round block → `round-log.py`.
- **`exit 2`** → a non-existing cycle folder.

`--require-review` is needed for the run **before the PASS**: the review must exist, and no open `<status:must_fix>` may remain. `--require-test-review` is **not** needed in training mode.

> **🔴 You do not rewrite evidence (VD3).** Fixing a failed gate is never rewriting the log, the test, the `DoD` or a finding — in training mode a failure is a failure description, not a fix.

**Test substance gate (TB1):**

```bash
python3 <platform-scripts-mappa>/test-substance-check.py specs/cycle-NN-<cycle-name>
```

`exit 1` → the round is **FAIL** (a test error), the receiving phase of the failure description is `06`.

#### B/2. The gate of the mandatory test reports (TR3)

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/<val-folder>/round-NN
```

- **`exit 0`** → the gate is ✓; write it into the report of the round.
- **`exit 1`** → a missing or empty artefact: call `as-test-runner` again **once** to produce the missing report (into the folder of the round), and run the gate again; a second failure → the round is `FAIL`, a failure description.
- **`exit 2`** → the `## <sec:cv_test_reporting>` section of `conventions.md` is missing or unfilled: **STOP + human**, with a failure description; with `test-report` in place of `<section>`: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->

#### C. The test review — does not run in training mode

`as-test-reviewer` is left out in training mode; one row into the step table: `skipped — training mode`. The content of the tests is measured by the two test points of the code review and by `test-substance-check.py`.

### Logging — the run log (`failure-counter.py`)

At the end of the round **a single** `failure-counter.py` call logs the result — do not write the entry and the counter by hand. The value of `--timestamp` is a concrete string (`YYYY-MM-DD HH:MM`, from a separate `date '+%Y-%m-%d %H:%M'` call; without command substitution).

```bash
# PASS:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result PASS --round-type <round-type> --timestamp "2026-08-06 14:32"
# the failed round — then the stop:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result FAIL --round-type <round-type> --timestamp "2026-08-06 14:32" \
  --failed-item "<exact test name/identifier>" [--failed-item "<another>" ...] \
  --details "<short reason>"
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result STOP --timestamp "2026-08-06 14:40" --details "<the reason of the stop>"
```

The `<round-type>` here is `full` (in a support-code round `support`); the `--details` value of the `STOP`: "training mode — without a fix". The `--failed-item` values of the FAIL entry are exactly the ones printed by `round-log.py close`. The "the next fix attempt may come" output after `FAIL` does not hold in training mode: the `STOP` follows. `exit 1` → an error in the call: fix the call, logging by hand is forbidden. At an environment error (`run-tests.py` `exit 4`) an `--result ENV` trace, and the stop.

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

## Failure — a failure description, without a fix

If any step of the round fails (a test, a plugin item, a review `<status:must_fix>`, the DoD, the tasks, the report gate, the test substance), or a `DT-NN` item is open, the round is `FAIL`, and the stop comes **without a fix**. **The validation does not set a status on the design documents.**

**The receiving phase** (the `<field:f_fv_phase>` field of the failure description, with a reason): the code is wrong → `06`; the generated documentation → `08`; a decision at the level of the spec / `DoD`, an environment error, a regression of another cycle → `none — a human decides`.

**What to do, in order:**
1. **The end state of the report:** `round-log.py close` with the result of the round (FAIL) and the `--final "FAIL (stopped)"` switch (if the round is already closed: `round-log.py final … --final "FAIL (stopped)"`).
2. **The logging:** the `FAIL`, then the `STOP` call of `failure-counter.py` (see above).
3. **The failure description:** the next free number:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-folder>
   ```

   The `path:` line of the output is the path of the file. The text is for a reader who does not know the cycle: full sentences, `file:line`, a relative link to the file of the evidence, without a rule code; the *Why it stopped* section says: **training mode — the validation does not fix**. You check the root cause before the description (at a configuration error: does the code read the key; at a code error: a local reproduction into the evidence folder) — the `Root cause` field is `verified` or `assumption`. Then the gate: `python3 <platform-scripts-mappa>/failed-validation.py check <the path of the description>`. The template:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

4. **The `after_validate` point on the stopping branch:** `plugin-run.py --point after_validate --stopped --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN` — once, before the closing commit.
5. **A single closing commit — mandatory**, with the failure description and the evidence of the round, by the `phase-commit.py --result stop` call of the message below.
6. **Signalling the stop to the user**, with this header: `[VALIDATE · <the failed item> · training mode — without a fix]`, by the message below (in place of the attempt counter of the header the same training mark stands; say the reason "the caller did not allow a fix" in training mode like this: "training mode — the validation does not fix"):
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

The round was a full round (or a support-code round), every test passed (with evidence — TR1/TR2), every point of the DoD is met, every task is `[x]`, every plugin of `validate_scan` is `PASS` or `SKIPPED`, the test report gate (TR3) is `exit 0`, `test-substance-check.py` is `exit 0`, and **the code review ran, without an open `<status:must_fix>` (RV1)**.

Steps:
1. **Close the `## <sec:round> N` block of the round** by step 5, refresh the header and the `## <sec:closing_summary>` section, then log: `failure-counter.py ... --result PASS --round-type full` (in a support-code round `--round-type support`).
2. **Close the failure descriptions** (if there is an unclosed `failed-validation-NN.md` under `test-report/<val-folder>/`):
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder <val-folder> --round N --timestamp "2026-08-10 11:40"
   ```
3. **The statuses:** `spec.md`, `plan.md` and `tasks.md` → `<status:done>` (left out in the `dev-test` round folder).
3.b **The `after_validate` point:** `plugin-run.py --point after_validate --round-dir <the folder of the round>` — `exit 0` → move on; `exit 2` → **no PASS**: the stopping branch.
4. **A single closing commit — mandatory**: done by the `phase-commit.py --phase 07` call of the closing message (with a non-default round folder `--folder <val-folder>`). The script first runs the closing gate.
<!-- INCLUDE:lang/07-validate.md#zaro-uzenet -->
   > **Place the direct, clickable link of `validation-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.
