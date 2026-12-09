---
phase: 04
name: as-write-tasks
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/plan.md status: <status:ready_for_tasks>"
output:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_implement>"
  - "specs/cycle-NN-<name>/tasks-questions.md (if a question comes up)"
  - "specs/cycle-NN-<name>/validate-input-from-prev.md (only if there is information to hand over, IP1)"
  - "specs/cycle-NN-<name>/plan-input-from-next.md (only when sending back, NX3)"
prev: as-write-test-plan
next: as-analyze
subagents: []
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
shared:
  - "shared/targeted-reading.md"
  - "shared/input-from-prev.md"
  - "shared/artifact-voice.md"
  - "shared/phase-commit.md"
  - "shared/write-boundary.md"
  - "shared/reopen-on-input.md"
  - "shared/quality-check-tasks.md"
  - "shared/questions.md"
  - "shared/fix-mode-tasks.md"
  - "shared/list-format.md"
  - "shared/input-from-next.md"
---
# 04 — Writing the tasks (training version: the model decides, it closes without a confirmation)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the task list is done in minutes, so it is shorter than the production version — no question and no confirmation, and the machine gate measures instead of the quality-check list. The structure of the task list, the plan references and the `<sec:plan_coverage>` table are complete: `05` and `06` work from them. It must not be used in a real project: a red warning at the top of the cycle files says so.

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 4 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · **4-tasks ←** · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite | `plan.md` = `<status:ready_for_tasks>`, and `analyze-gate-check.py --plan-only` **run by you** returned `0` (EG1). |
| The job | The exact breakdown of `<sec:planned_changes>` into tasks that can be ticked off — no extension, no narrowing. |
| On every task | A marker (`[RED]` / `[GREEN]` / `[OPS]` / `[CHECK]`), the file path, `— plan [P-…]`; on a test task `— test [TC-NN]` / `[TS-NN]`. |
| Written in full | The tasks, the plan references of the group headers, the `<sec:plan_coverage>` table. |
| Marked empty | `<sec:test_coverage>` — heading, empty table, under it `<status:training_unused>`. |
| Decisions | **You decide** a task-level open point (`tasks-questions.md`, closed, `<status:training_model_decision>`). |
| Closing | **Mechanical gate** (`analyze-gate-check.py` full mode) → `<status:ready_for_implement>`, phase commit, **without a confirmation**; the decision table in the closing message. |

---

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file, use that; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before you move on.
1. **`conventions.md` existence check:** if it does not exist, STOP — they should return to phase `00`. _(The phase runs on the feature branch of the cycle; in a No-VCS project the commit is skipped.)_
2. **The status of `plan.md`:** if it is not `<status:ready_for_tasks>`, do not start writing a tasks list — back to phase `03` (with `<status:ready_for_test_plan>` to `/as-write-test-plan`).
3. **The gate of the plan — you run it (EG1), as the first script call of the phase:**

<!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    python3 <platform-scripts-mappa>/analyze-gate-check.py --plan-only specs/cycle-NN-<cycle-name>
    ```

    - **`0`** → continue.
    - **`1`** → **STOP, do not start writing a tasks list.** List the `## <status:must_fix>` items with the `<ui:mk_target_phase>` marking, and direct the user back to phase `03`. You do not fix the plan.
    - **`2`** → a usage error → report it, do not guess.

<!-- INCLUDE-ON-DEMAND:shared/reopen-on-input.md | your document already stands at a closed status, and an open input waits in the cycle (a failure description, a bug ticket, a drift, a sent-back item — `*-input-from-next.md`) -->

---

## Plugin anchors

At the phase's anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`, with the cycle folder). No bound instance → one line, and go on. The anchors' output goes into git with the phase's closing commit.

- **`before_tasks`** — now, after the prerequisites: `plugin-run.py --point before_tasks --cycle-dir specs/cycle-NN-<cycle-name>`. `exit 2` → stop, a human decides.
- **`after_tasks`** — before writing the status and the closing commit (`plugin-run.py --point after_tasks --cycle-dir …`). `exit 2` → no status change and no commit: a human decides. On the stop branch it runs with `--stopped`.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

## Continuing after an interrupted run

Read the current state of `tasks.md`, find the first incomplete part (a group without a closing `[CHECK]`, a `[RED]` without its pair, an uncovered `[P-…]`), and continue from there — do not start again. If the list looks complete, run the mechanical gate, and close.

---

## What you have to do

Create `specs/cycle-NN-<cycle-name>/tasks.md` according to *Tasks structure* (if it already exists: complete it, do not start again). **Do not implement anything.**

- **Only by the `<sec:planned_changes>` and the test sections of the plan:** the list is the exact breakdown of the plan — it neither extends nor narrows the scope.
- **A task-level open point** (breakdown, order, sub-scope): you decide, and record it as a closed question in `tasks-questions.md` (`<status:training_model_decision>`).
- **If a task cannot be described concretely** (no affected file, no completion criterion), that is a plan gap: a send-back to `03a` or `03b` (`plan-input-from-next.md`, NX3), and you stop. You do not touch `plan.md`.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

---

## Context loading rules

- Read only `plan.md`; the spec and the source files have already been processed in the plan phase.
- Open a source file only if a task path needs it and the plan does not give it.
- **`tasks-input-from-prev.md`** (if it exists): build every `[ ]` item in as a task or an ordering constraint, or drop it with a reason, and tick it off. If you have something to hand over to `07`, it goes into `validate-input-from-prev.md` (IP1).

<!-- INCLUDE-ON-DEMAND:shared/input-from-prev.md | you read a `*-input-from-prev.md` or `spec-input-for-upcoming.md` file, or you write an item meant for the next phase / cycle -->

<!-- INCLUDE-ON-DEMAND:shared/input-from-next.md | you write or read an item of a `*-input-from-next.md` -->

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Task format

```md
<!-- INCLUDE:lang/04-write-tasks.md#task-formatum -->
```

- **A plan reference on every task (PID1):** at the end of the line `— plan [P-…]`, with the stable identifier (not an ordinal). Exactly one primary ID; another relevant section in parentheses (`(see also: [P-CONFIG])`). It may only point at a plan section bearing a `[P-…]` identifier. If several tasks share an ID, each gets a parenthesized sub-scope (`(config files)` / `(unit test)`).
- **A marker on every task:** `[RED]` writing a test (it precedes its `[GREEN]` pair; a browser E2E test after the implementation is `[GREEN]`), `[GREEN]` implementation, `[OPS]` only a step that modifies no repo file (build, deploy, manual configuration), `[CHECK]` verification — at least one at the end of every logical group.
- **The command of a `[CHECK]` is runnable verbatim (T5):** no `{round}`, `{n}` or other unfilled placeholder in it. If only a later phase knows the location, it is not a `[CHECK]` but a row of the plan's `<sec:machine_run_table>`.
- **Parallelization (`⟂ Tkkk`):** only between tasks with disjoint file sets; a `[CHECK]` is never parallel with the task that writes the artifact it runs.
- **Numbering:** `Tnnn` in the logical groups, `TLASTn` in the documentation group (only if the plan explicitly asks for documentation outside `docs-generated/` and the component READMEs). There is no status-updating task.
- **The description is a navigation point:** an active verb, one line, the file path; the detail lives in the plan, you do not copy it over.

---

## Tasks structure

```md
<!-- INCLUDE:lang/04-write-tasks.md#tasks-struktura -->
```

- **The plan reference of the group header (B):** at the end of every `## <group>` title, the `[P-…]` identifiers covered by the group.
- **🔴 The `<sec:plan_coverage>` table (C) — complete in training mode too:** at the closing you go through the `[P-…]` sections of the plan, and collect the tasks referencing each of them. Every ID appears; a row without a task gets `—` and a one-sentence reason.
- **The test reference in the task line (TI2):** at the end of every test-writing `[RED]` and every test-running `[CHECK]` line `— test [TC-NN]` / `— test [TS-NN]`, only with existing identifiers of the plan. Every plan test gets an owner: a task that writes it, and a `[CHECK]` that runs it.
- **Every test to be run is a separate `[CHECK]` (TX1):** exactly one test identifier per line, built on the `<field:f_test_run>` command of the plan, with a filter (`-k`, `-t "<name>"`) (T6); the output file is unique per task.
- **The `<sec:test_coverage>` table (D) stays empty in training mode:** its heading, an empty table (`Plan test (TS-NN / TC-NN / category)` · `Creating task` · `Running task` · `Note`), under it `<status:training_unused>`.
- **The closing groups:** the `<sec:regression_review_group>` is left out in training mode (the `<sec:regression_impact>` table of the plan is empty); the `<sec:documentation_group>` is only needed if the plan explicitly asks for a documentation update.

**A good task:** it touches at most 2 files and covers one single logical change; it is concrete; a change appears in only one task.

---

## Stopping rules

In training mode you decide a task-level question yourself. You stop:

- if the gate of the plan returns `1` (see *Prerequisite*, point 3);
- if a task cannot be specified, or no task can be worded for a `<sec:planned_changes>` entry — a send-back to `03a` / `03b` (NX3);
- if the plan and the existing code contradict each other, or there is an unresolvable circular dependency between the tasks.

---

## Status handling

### The mechanical gate before closing (M)

The same deterministic gate that is the first step of `05-analyze`, on the whole of the plan and the task list; the training installation uses the training profile of the gate, which accepts a `<status:training_unused>` section:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name>
```

- **`0`** → you may close; the `## <status:nice_to_have>` and the `## <sec:inventory>` block are informative.
- **`1`** → no status change. Fix the **`<ui:mk_target_phase>: 04`** items now, and run again; report the `03` / `02` items according to the *Stopping rules* — you do not fix a deficiency of the plan or of the spec.
- **`2`** → a usage error → report it, do not guess.

### Closing — without a confirmation

After the `0` of the gate, without a question, in one sequence of steps:
1. **the `after_tasks` anchor** (on `exit 2` no status change and no commit);
2. **the *write boundary* is checked by the closing call, before the commit (WB3)** — on `OUTSIDE` it stops without a commit;
3. the status of `tasks.md` is `<status:ready_for_implement>`;
4. **commit** according to the *Phase-closing commit* below (`<PHASE-TAG>` = `04-tasks`).

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

In the block above, the value of `<PHASE-TAG>` in this phase is: **`04-tasks`**, and the closing status is: **`<status:ready_for_implement>`**.

If the status is `<status:ready_for_implement>` **but the phase-closing commit is missing** (`git log -1 --oneline` does not show the `cycle-NN: 04-tasks` commit), commit first. Do not start implementing or analyzing.

**The closing message:** the phase's own sentence, then the decision table (the question · the decision · one word of reason), and the summary line of the gate — then the output of `phase-commit.py`:
<!-- INCLUDE:lang/04-write-tasks.md#zaro-uzenet -->
> **Place the direct, clickable link of `tasks.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`: the script's output is the end of the answer, nothing after it.

---

<!-- INCLUDE:shared/questions.md#questions-form -->
