---
phase: 03b
name: as-write-test-plan
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/plan.md status: <status:ready_for_test_plan>"
  - "analyze-gate-check.py --plan-code-only = 0 (the phase runs it itself)"
output:
  - "specs/cycle-NN-<name>/plan.md status: <status:ready_for_tasks> (the test-plan sections)"
  - "specs/cycle-NN-<name>/plan-questions.md (continuous Qnn)"
  - "specs/cycle-NN-<name>/tasks-input-from-prev.md and/or validate-input-from-prev.md (IP1)"
  - "specs/cycle-NN-<name>/spec.md and spec-questions.md (only for a small gap fixed in place, with a fresh stamp)"
prev: as-write-code-plan
next: as-write-tasks
subagents:
  - "agents/as-researcher.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
shared:
  - "shared/targeted-reading.md"
  - "shared/plan-self-contained.md"
  - "shared/dereferencing.md"
  - "shared/spec-artifact-transfer.md"
  - "shared/plan-section-ids.md"
  - "shared/test-scenario-design.md"
  - "shared/input-from-prev.md"
  - "shared/artifact-voice.md"
  - "shared/phase-commit.md"
  - "shared/write-boundary.md"
  - "shared/reopen-on-input.md"
  - "shared/drift.md"
  - "shared/quality-check-plan-test.md"
  - "shared/subagent-missing.md"
  - "shared/questions.md"
  - "shared/list-format.md"
---
# 03b — Writing the test plan (training version: the model decides, a short test plan)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the test plan is done in minutes, so it is shorter than the production version — there is no question round, the tests stand in a short form, and the sections only production work needs stay empty and marked. Whatever a later phase or a script reads is complete. It must not be used in a real project: a red warning at the top of the cycle files says so.

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 3b (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3a-code-plan · **3b-test-plan ←** · 4-tasks · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite | `plan.md` = `<status:ready_for_test_plan>`, and `analyze-gate-check.py --plan-code-only` **run by you** returned `0`. |
| Scope | **Only the test plan.** You do not rewrite the code half — only with the allowed extensions (see *What you have to do*). |
| Decisions | **You decide** the E2E test strategy and every other open point, as a closed `Qnn` entry with the `<status:training_model_decision>` marker. |
| Written in full | The test identifiers (`TS-NN`, `TC-NN`), the `<sec:machine_run_table>` machine-readable run table, the `[P-…]` identifiers, the `<sec:execution_order>` and the `<sec:verification_strategy>`. |
| Written short | `<sec:testing_strategy>`, `<sec:e2e_infrastructure>`, the `TS-NN` scenarios (header, purpose, the key steps), the test tables. |
| Marked empty | `<sec:spec_coverage>`, `<sec:regression_impact>` — heading, empty table, under it `<status:training_unused>`. |
| Closing | **Mechanical gate** (`analyze-gate-check.py --plan-only`) → `<status:ready_for_tasks>`, stamp, phase commit after **the closing question** (the confirmation, or an external review on the draft); the decision table in the closing message. |

---

## What you have to do

**You write the TEST HALF of the plan**, into the same `specs/cycle-NN-<cycle-name>/plan.md` file whose code half `03a-write-code-plan` has already closed. Your deliverable follows the table of *Plan structure*: `<sec:testing_strategy>`, `<sec:plan_test_scenarios>`, `<sec:machine_run_table>`, `<sec:e2e_infrastructure>`, `<sec:regression_impact>`, `<sec:test_specification>`, `<sec:execution_order>` and `<sec:verification_strategy>`.

**What you do NOT write:** the sections of the code half (`<sec:goal_and_approach>`, `<sec:affected_components>`, `<sec:environment_coords>`, `<sec:planned_changes>`, `<sec:new_dependencies>`, `<sec:config_build_changes>`, `<sec:schema_artifacts>`). From these you **copy literal values** into your test sections.

**The allowed extensions into the code half:** a new row in `<sec:reverse_coverage>` for your own test sections; a new `[P-…]` entry in `<sec:planned_changes>`, **exclusively for a test artifact** (test file, fixture, mock, test helper), with the `**<field:f_purpose>:**` line; a new paragraph about a test-side risk in `<sec:risks_and_decisions>`; filling in the `→ 03b` cells of `<sec:config_lifecycle>`. A `[P-…]` entry for production code you write in training mode too only if the test cannot be planned without it: as a decision, with a closed question in `plan-questions.md` (`<status:training_model_decision>`), with a one-sentence reason.

**A small gap, fixed in place.** A table row, a coordinate, a marking, or tightening a DoD or test-case sentence, without production code: **you decide it and write it in** (in training mode without an approval). Its trace is a closed question in `plan-questions.md` (for a spec fix in `spec-questions.md`): `- [x] Qnn → fixed in place in 03b: <what changed>` `<status:training_model_decision>`. Then rerun the `--plan-code-only` gate; for a spec fix also the two machine checks of `02` (`--paths-only`, `--temp-only`), and the `**<field:f_gate>:**` line of the spec gets a fresh stamp. For a substantive change (a new production `[P-…]`, a new or dropped requirement) there is no send-back either: by the training rule you decide — you write the decision into the code half, you do not extend the spec but record the missing requirement as an assumption —, with the same kind of closed question.

**An item outside the cycle.** If a `DoD-NN` can only be proven after the merge or the deploy, and the spec does not mark it, you write the marking into the line of the item yourself (a small gap): `[outside the cycle: <who verifies — CI / release / by hand>]`. A marked item needs no scenario.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

---

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file, use that; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before you move on.
1. **`conventions.md` existence check:** if it does not exist, STOP — go back to phase `00`.
2. **Working-tree check (only with VCS):** run `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (Skipped in a no-VCS project.)
3. **The status of `plan.md`:** `<status:ready_for_test_plan>` → go on. `<status:draft>`, or `<status:open_questions>` without the PASS stamp of `**<field:f_gate_code>:**` → the code plan has not been closed: STOP, back to `/as-write-code-plan`. Already `<status:ready_for_tasks>` → the test plan is done: do not start over.
4. **The gate of the code plan — you run it:**

<!-- INCLUDE:shared/python-cmd.md -->

   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --plan-code-only
   ```

   - **`0`** → you may continue.
   - **`1`** → in training mode there is no send-back, and you do not ask. A **small gap** (a table row, a coordinate, a marking, tightening a DoD or test-case sentence, without production code) you fix in place, its trace is a closed question in `plan-questions.md` (for a spec fix in `spec-questions.md`): `- [x] Qnn → fixed in place in 03b: <what changed>` `<status:training_model_decision>`. On a **substantive** item (a new production `[P-…]`, architecture, a new or dropped requirement) you decide as an assumption — you write the decision into the code half, you do not extend the spec —, with a closed question: `- [x] Qnn → assumption: <the decision, with a one-sentence reason>` `<status:training_model_decision>`. Then you rerun the gate; you stop only if the second run gives `1` too.
   - **`2`** → a usage error → report it, do not guess.

<!-- INCLUDE-ON-DEMAND:shared/reopen-on-input.md | your document already stands at a closed status, and an open input waits in the cycle (a failure description, a bug ticket, a drift) -->
<!-- INCLUDE-ON-DEMAND:shared/external-review-input.md | the entry wrote a line about the external review (PR / MR) of the spec or the plan, or a `spec-pr-result-*.md` / `plan-pr-result-*.md` result file stands in the folder of the cycle -->

<!-- INCLUDE-ON-DEMAND:shared/drift.md#drift-rules | a change of the approved spec or plan comes up (a mechanical fix or a drift) -->

---

## Plugin anchors

At the phase's anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`, with the cycle folder). No bound instance → one line, and go on. The anchors' output goes into git with the phase's closing commit.

- **`before_plan_test`** — now, after the prerequisites: `plugin-run.py --point before_plan_test --cycle-dir specs/cycle-NN-<cycle-name>`. `exit 2` → stop, a human decides.
- **`plan_test_sources`** — right after it, before the draft: `plugin-run.py --point plan_test_sources --cycle-dir specs/cycle-NN-<cycle-name>`. The reports of the instances that ran are mandatory sources of the draft, and the `## <sec:plan_test_sources>` subsection goes into the document (`- <instance>: <title> — <URL>`). `exit 1` → in training mode you retry once (the `SOURCE-RETRY:` line of the output); if it fails again, the line of the instance is `- <instance>: no source — <reason>`, and you go on.
- **`plan_test_review`** — after the `0` of the mechanical gate: `plugin-run.py --point plan_test_review --cycle-dir …`. `exit 1` → fix the printed items, and run only the failed instance again (`--attempt <n> --only <instance>`, at most 3 attempts).
- **`after_plan_test`** — before writing the status and the closing commit (`plugin-run.py --point after_plan_test --cycle-dir …`). `exit 2` → no status change and no commit: a human decides. On the stop branch it runs with `--stopped`.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

## Continuing after an interrupted run

Read the test sections of `plan.md` and `plan-questions.md`: which section is already there according to the table of *Plan structure*, and whether the machine-readable run table is filled in. Add what is missing, do not start over; if everything is there, run the mechanical gate, and close.

---

## Decisions in training mode

`plan-questions.md` is the **shared** register of 03a and 03b: you leave the closed entries untouched, and append a new one to the end of the list with the next free `Qnn` number.

- **The E2E test strategy is your first entry** — unless there is already a closed question about it. Look at the existing test infrastructure (`conventions.md` and the existing tests), and choose the level: a real containerized stack / partial mocking / full mocking. The choice goes onto the list closed, with a reason.
- Every further open point (mocking level, test data, a missing value) the same way: your own recommendation is the decision.
- **What cannot be decided:** a destructive step touching a real, shared environment (`<status:scope_shared_remote>`), or a missing secret. In training mode you do not plan this test — you mention it with one row in the decision table.

<!-- INCLUDE:shared/questions.md#questions-form -->

---

## Handover between phases (`*-input-from-prev.md`) — IP1

**What you read:** `specs/cycle-NN-<cycle-name>/plan-input-from-prev.md`, if it exists. Either build every `[ ]` item into the appropriate section of `plan.md`, or drop it with a reason, and tick it off. If the file does not exist, continue.

**What you may write into:**
- **`tasks-input-from-prev.md`** — for **04**: a preparatory step, an ordering constraint needed at the task breakdown.
- **`validate-input-from-prev.md`** — for **07**: a runtime prerequisite that only becomes relevant at the validation.
- **`spec-input-for-upcoming.md`** (in your own cycle folder) — for the **next cycle**; only a one-line pointer goes into the roadmap.

<!-- INCLUDE-ON-DEMAND:shared/input-from-prev.md | you read a `*-input-from-prev.md` or `spec-input-for-upcoming.md` file, or you write an item meant for the next phase / cycle -->


---

## Context loading rules

- **The code half of `plan.md`** — your main input: `<sec:environment_coords>`, `<sec:planned_changes>`, `<sec:config_lifecycle>`, `<sec:reverse_coverage>`.
- **`spec.md`** — only the `<sec:test_specification>` and the `<sec:definition_of_done>`.
- **`conventions.md`** — the test tools and the `**<field:f_test_categories>:**` dictionary (`## <sec:cv_test_execution>`).
- **`specs/test-conventions.md`** — if it exists: only the recipe the cycle needs, copied in (not referenced).
- **No `as-researcher`** — the code plan has already found what is needed.

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Plan structure — the test half

<!-- INCLUDE:shared/plan-section-ids.md -->

You write your own sections **BEFORE `<sec:risks_and_decisions>`**, in the normal order. In training mode like this:

| Section | In training mode |
|---|---|
| `## <sec:testing_strategy>` | short: which tests are needed, what we mock (per your E2E decision) |
| `### <sec:plan_test_scenarios>` | short `TS-NN` blocks (see below); with unit tests only, the heading and `<status:training_unused>` |
| `### <sec:machine_run_table>` | **in full** (see below) |
| `### <sec:e2e_infrastructure>` | short: the level, the start / stop command of the stack verbatim; if the project says `<field:f_https_everywhere>: yes`, and a test calls a local mock without TLS, the address goes onto the `#### <sec:plan_http_exceptions_test>` list (`- <host:port> — <reason>`) |
| `### <sec:regression_impact>` | heading, empty table (`TI` · `Test file / E2E script` · `Why it is affected`), under it `<status:training_unused>` |
| `## <sec:test_specification>` | one sentence about the approach |
| `### <sec:spec_coverage>` | heading, empty table (`Spec source` · `Plan test case(s)` · `Level`), under it `<status:training_unused>` |
| `### <sec:unit_tests>` · `### <sec:integration_tests>` · `### <sec:e2e_tests>` | the `TC-NN` tables (see below); a level that is not needed gets the heading and `<status:training_unused>` |
| `## <sec:execution_order>` | a numbered list, by the dependencies |
| `## <sec:verification_strategy>` | the targeted commands (narrowed to a file, not the whole suite) |

Left out: the `.http` form of the `TS-NN` blocks and their cleanup line (if there is nothing to clean up), the test-file data sheet (`TA1`) apart from the run command line, mapping the existing tests to `TI-…`, the TLS test pairs.

### The test identifiers (TI1)

`TS-NN` — a runnable scenario (integration / E2E / manual), under `<sec:plan_test_scenarios>`. `TC-NN` — one test case in the table of `<sec:unit_tests>` / `<sec:integration_tests>` / `<sec:e2e_tests>`. Both from `01`, continuous and unique across the cycle; `tasks.md` and `07` refer to them, so you never change a number later. Every test identifier gets an owner in `04` (one task writes it, one `[CHECK]` runs it) — make it the size one command can run on its own (`-k`, `-t "<name>"`).

### A short `TS-NN` scenario

```md
#### TS-01 [local] — <the name of the scenario>  (DoD-01, DoD-03)

**<field:f_what_we_test>:** <the behaviour as a decidable claim, and which DoD item it proves>
**<field:f_prerequisite>:** <the state it starts from — a reference to `<sec:e2e_infrastructure>` is enough>

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | <what we do> | `<a literally runnable call>` | `<a concrete, checkable value>` |
```

- **The scope label in the header — `[local]` or `[remote]` (EV8), an English literal.** `remote` is every scenario that calls even one component not running on the local machine. **The exception (EV10):** a read-only manual scenario (`[CHECK]` steps, no REST log) started from the local machine with a local CLI (`glab`, `kubectl get`) is `[local]` even against a remote system.
- **The `DoD-NN` in the header:** every unmarked `DoD-NN` has at least one `TS-NN` or `TC-NN`.
- **The step table brings the key steps** (typically 1–3 rows): the call is literally runnable, the expected result is a concrete value (status code, field, text) — "runs successfully" cannot be decided. Coordinates, users, ports literally, without placeholders.

### The `TC-NN` test table

```md
#### `<test file path>` (new)

**<field:f_test_run>:** `<the command narrowed to this file, runnable verbatim>`

| TC-ID | <field:f_what_it_checks> | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-01 | <the behaviour as a claim + the `DoD-NN`> | ... | ... | ... |
```

The `<field:f_test_run>` line is the command of the `[CHECK]` tasks of `04` — so you write it in training mode too. A test file, fixture or mock that does not exist yet is a new `[P-…]` entry in `<sec:planned_changes>` (a test artifact).

### <sec:machine_run_table> (run-tests.py) — **mandatory (TP4)**

`run-tests.py` runs the tests in `06` and `07` from this table — you fill it in **completely** in training mode too, with exactly these columns:

| Category | Type | Prerequisite | Command | Result file | Format | Cleanup | <field:f_environment> | <field:f_phase> | <field:f_preparation> | <field:f_workdir> |
|---|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `<the verbatim command, with a machine reporter>` | `junit.xml` | junit | — | local | <status:phase_implement>, <status:phase_validate> | — | — |
| e2e | nehez | `<the reachability probe of the target>` | `<the command with the target host>` | `<file>` | junit | `<the tear-down script>` | `<remote — the name of the target environment>` | <status:phase_validate> | `<the stack start script>` | — |

**Rules for filling it in:**
- **The category (KT2):** from the `**<field:f_test_categories>:**` dictionary of `conventions.md` — do not invent a new name.
- **The type:** `gyors` (unit / integration / typecheck) or `nehez` (E2E / regression). _(The values of the `--type` flag of the script, not translated.)_
- **The `Prerequisite`, `Command` and `Cleanup` cells hold commands only (PH2):** several commands along `;` / `&&`, a pipe as `\|`, explanations outside the table. **<field:f_preparation>** prepares (the stack start script), **Prerequisite** only checks (a probe), **Cleanup** tears down. An empty cell: `—`.
- **The result file and the placeholders:** a path relative to the repo; `{round}` is the full round folder (`--junitxml={round}/unit.xml`), no `test-report/` goes before it; `{phase}` is the phase folder relative to `test-report/`.
- **The format:** `junit` (recommended) or `text` (then a verbose command: `pytest -v`).
- **<field:f_environment> (EV2–EV5):** `local` or `remote`. In a non-local row the `Command` literally contains the target host, the `Prerequisite` probes the same host, and `localhost` / `127.0.0.1` may not stand in it.
- **🔴 <field:f_phase> — which phase runs it (PH1), mandatory and explicit.** The cell is a comma-separated list of `<status:phase_implement>` (the dev loop of `06`), `<status:phase_validate>` (`07` and the PR round) and `<status:phase_dev_test>` (the dev test after the deploy); an empty cell, `both` or any other value is an error (`run-tests.py` stops with `exit 3`). **A test proving a `DoD-NN` can never be `<status:phase_implement>` only** — `07` joins from the evidence of the validation round. A `<status:phase_dev_test>` row may only be written next to a filled `## <sec:cv_deploy>`, with a non-local `<field:f_environment>`; the default phase of a non-local category is `<status:phase_dev_test>`.
- **Deploy rows — per the `<sec:plan_deployment>` decision of `03a`.** With `<field:f_deploy_trial>: yes`, depending on the trial target, a `sandbox` row or a `package-smoke` row with the **<field:f_smoke_config>** field (PS1, DA2–DA4); with `<field:f_dev_deploy_validate>: yes` at least one `<status:phase_dev_test>` row. In a project without PRs, with a `ready` deploy and `<field:f_cycle_dev_test>: yes`, either an own `<status:phase_dev_test>` row, or in the `<sec:plan_deployment>` subsection `**<field:f_dev_test>:** <status:dev_test_none> — <reason>` (PH3). The gate names it if one is missing.

---

## Stopping rules

In training mode you decide a question that comes up yourself (*Decisions in training mode*). You stop:

- if the gate of the code plan returns `1` (see *Prerequisite*, point 4);
- if the test would need a change of production code or a new requirement — you do not send it back: you decide (*What you have to do*), and record it as a closed question;
- if the closing mechanical gate still returns `1` after the third fix — list the remaining items.

---

## Status handling

### The mechanical gate before closing (M)

After writing the test sections run the gate of the full plan (`tasks.md` does not exist yet, therefore `--plan-only`); the training installation uses the training profile of the gate, which accepts a `<status:training_unused>` section:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --plan-only
```

- **`0`** → the `plan_test_review` anchor; if it lets you on too, you may close.
- **`1`** → no status change. A `<ui:mk_target_phase>: 03b` item is yours: fix it, and run again. An item on the code half or on the spec you also decide and fix yourself (*What you have to do*), with a closed question.
- **`2`** → a usage error → report it, do not guess.
<!-- INCLUDE:shared/training-gate-lines.md -->

After the `0` the stamp goes into the header of `plan.md`, **below** the `**<field:f_gate_code>:**` line (do not overwrite that one), and the summary line of the gate (`ANALYZE-GATE: …`) into your closing answer:

```md
**<field:f_gate>:** analyze-gate-check --plan-only — PASS, 0 Must fix (YYYY-MM-DD)
```

### Closing — the closing question

**The closing question** (after the `0` of the gate and the review anchor): <!-- INCLUDE:lang/03b-write-test-plan.md#statusz-megerosites -->

<!-- INCLUDE:shared/training-closing-question.md -->

After the confirmation, without a further question, in one sequence of steps:
1. **the `after_plan_test` anchor** (on `exit 2` no status change and no commit);
2. the status of `plan.md` is `<status:ready_for_tasks>`;
3. **the *write boundary* is checked by the closing call, before the commit (WB3)** — on `OUTSIDE` it stops without a commit;
4. **commit** according to the *Phase-closing commit* below (`<PHASE-TAG>` = `03b-test-plan`).

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

In the block above, the value of `<PHASE-TAG>` in this phase is: **`03b-test-plan`**, and the closing status is: **`<status:ready_for_tasks>`**.

If the status is `<status:ready_for_tasks>` **but the phase-closing commit is missing** (`git log -1 --oneline` does not show the `cycle-NN: 03b-test-plan` commit), commit first. **Do not even create `tasks.md`** (PE1): writing tasks is the job of `04-write-tasks`, from a fresh context.

**The closing message:** the phase's own sentence, then the decision table (the question · the decision · one word of reason), and the summary line of the gate — then the output of `phase-commit.py`:
<!-- INCLUDE:lang/03b-write-test-plan.md#zaro-uzenet -->
