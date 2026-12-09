---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / FAIL)"
  - "specs/cycle-NN-<name>/analyze/iter-NN/analyze-task.md (the work list of the fixing step)"
prev: as-write-tasks
next: as-implement
subagents:
  - "agents/as-analyzer.md"
  - "agents/as-analyzer-exec.md"
  - "agents/as-spec-fixer.md"
  - "agents/as-plan-fixer.md"
  - "agents/as-tasks-fixer.md"
shared:
  - "shared/targeted-reading.md"
  - "shared/phase-commit.md"
  - "shared/subagent-missing.md"
  - "shared/list-format.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
---
# 05 — Analyze (training version: two analyses, one fixing step)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the analysis runs in minutes, so it is shorter than the production version — **two** parallel analyses instead of four, **one** fixing step per target phase, and if there was a fix, a short closing check on the fixed parts. It must not be used in a real project: a red warning at the top of the cycle files says so.

We are developing software with spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 5 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` exists, clean working tree. |
| Fresh base (BR1) | If the main branch moved ahead since the cycle branch, the phase **brings it in** BEFORE the analyze. The result is recorded by the `<field:f_analyzed_state>` line of the report header. |
| Your role | **Orchestrator (read-only):** you do not edit a design document — you conduct, write the report, ask, flip statuses. |
| Two analyses | The diagnosis of iteration 1 runs **two analyses** at once: the `as-analyzer` subagent **without a scope** (categories 1–5) and the `as-analyzer-exec` subagent (category 6, executability) — next to them the mechanical gate. |
| Three severities | `<status:must_fix>` (closed criteria list, `MK1`–`MK6`, with evidence — fixed without asking) · `<status:suggested>` · `<status:nice_to_have>`. |
| Choosing what to fix | After iteration 1 **you decide** on the `<status:suggested>` and `<status:nice_to_have>` items, by your own recommendation — without a question; the report and the closing message list your decisions. |
| One fixing step | If the task list of the iteration is not empty: **one** fixer call **per target phase** (in the order 02 → 03 → 04), without downstream re-derivation, then the write boundary and the mechanical gate once. |
| Closing check | After a fix, iteration 2: the mechanical gate on the whole cycle, the two analyses only on the fixed parts (`--since HEAD`). Clean → `PASS`; a new `<status:must_fix>` → `FAIL`, without another fix. |
| PASS / FAIL | `PASS`: nothing to fix, or the closing check is clean. `FAIL`: a `<status:must_fix>` remained after the fix. |
| Phase-closing commit | **Mandatory, on both branches** — following the procedure of the *Phase-closing commit* section (PC1). |

---

## Your role: orchestrator (read-only invariant)

1. **You do not edit a design document yourself** (`spec.md`, `plan.md`, `tasks.md`). The content fixes are done by the fixer subagents (= the Fix mode of phases 02/03/04). What you write: `analyze-report.md` and the task list of the iteration (`analyze/iter-NN/analyze-task.md`); on the design documents you only flip the **status field** (putting on and taking off the `[analyze-loop]` marker).
2. **The diagnosis belongs to the analyses** (`as-analyzer`, `as-analyzer-exec`) and to the mechanical gate. You write the merged findings into the report, decide what we fix, and conduct the single fixing step.

---

## The folder of the analysis (AD1)

**Every** file of the analysis goes into the `analyze/` subfolder of the cycle:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md · *-questions.md      ← the design documents (the fixers write them)
└── analyze/
    ├── analyze-report.md    ← the diagnosis and the audit trail (you write it)
    ├── iter-01/
    │   ├── analyze-task.md  ← the work list of the fixing step (you write it)
    │   └── gate-findings.md ← the gate log (the gate writes it)
    ├── iter-02/             ← only at the closing check
    └── slices/              ← the `--emit-slices` output of the gate; hides itself with `.gitignore`
```

> **Old cycles:** if `analyze-report.md` stands in the **root** of the cycle from an earlier run, **move it** (`git mv`) into the `analyze/` folder at the start of the phase, and note it in one line in the report.

---

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file, use that; otherwise offer the newest `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

1. **`conventions.md` existence check:** read `conventions.md` in the project root. If it does not exist, **STOP** — tell the user to go back to the `00` project setup phase (`/as-project-setup`), and do not continue.

2. **Tasks status:** read the status of `specs/cycle-NN-<cycle-name>/tasks.md`. **If it is not `<status:ready_for_implement>`, STOP** — go back to the `04` tasks phase. (Exception: `<status:ready_for_implement> [analyze-loop]` — an earlier run was interrupted, see "Continuing after an interrupted run".)

3. **Working tree check (only with VCS):** run: `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (Skipped in a no-VCS project.)

4. **🔴 Fresh base (BR1 — only with VCS, conditional):** check whether the main branch moved ahead:

   ```bash
   git fetch origin
   git log --oneline HEAD..origin/main
   ```

   _In a repo without a remote work with the local `main`, without `git fetch`. In place of `main` goes the **<field:f_main_branch>** field of `## <sec:cv_git_conventions>` in `conventions.md`._

   - **Empty list** → nothing to do.
   - **Not empty** → **before** bringing it in, note the tip of the cycle branch (`PRE=$(git rev-parse HEAD)`), then bring in the main branch: on an unpushed branch `git rebase origin/main`, on a pushed branch `git merge origin/main`. Do not ask for a separate permission. If `specs/roadmap.md` conflicts: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` (`exit 1` → STOP, the script names the section). **On any other conflict STOP**: list the conflicting files, and ask for a decision.
   - **After bringing it in, the REBASE FILE LIST (BR1/a):** `git diff --name-only "$PRE" HEAD -- . ':(exclude)specs/*'` — if not empty, it goes into the input of **both analyses**, as a focus.
   - **The result is recorded by the report header:** the `<field:f_analyzed_state>` line is the SHA of the main branch (`git rev-parse origin/main`), the name and tip of the cycle branch, and whether bringing it in was needed. The `06` compares this with the state at its own run. (In a no-VCS project the value of the line is `—`.)

---

## Plugin anchors

At the phase's anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`, with the cycle folder). No instance wired in → one line, and move on. The anchors' output (`specs/cycle-NN-<cycle-name>/plugins/<anchor>/`) goes into git with the closing commit of the phase. After a stop (`exit 2`), once the fix is done, the anchor can be called again — it runs again.

- **`before_analyze`** — **now**, after the prerequisites, before the work:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_analyze --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  It runs once: a re-entry gets the recorded result. `exit 2` → stop, a human decides: the phase does not start working.
- **`analyze_scan`** — in step 0 of both iterations, with the folder of the iteration:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-NN
  ```

  `exit 1` → the printed `fixable-item: "<instance>: <id>"` items are `<status:must_fix>` items: in iteration 1 they go into the table of the report and onto the work list of the fixing step (their id is `<instance>: <id>`), the text of the item decides the target phase (an error of the spec, the plan or the tasks → `as-spec-fixer` / `as-plan-fixer` / `as-tasks-fixer`); if an item fits none of them, stop (a human decides). In the closing check they give `FAIL`. `exit 2` → stop, a human decides.
- **`after_analyze`** — before the closing, after the gate of the report: on the PASS branch before the closing commit (`plugin-run.py --point after_analyze --cycle-dir …`); on the FAIL branch with `--stopped` (there every `FAIL_*` only warns). `exit 2` on the PASS branch → no closing commit: a human decides; after the fix the anchor can be called again.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

## Continuing after an interrupted run

```
1. Does any design document carry the `[analyze-loop]` marker?
   → Yes → the fixing step was interrupted. Read analyze/iter-01/analyze-task.md:
     restart the same fixer with the open [ ] and `under fix` items (the fixer reports
     a fix already made as fixed); you answer an open *-questions.md question first.
     Then continue from point 4 of "The training run".
2. No marker, but analyze-report.md exists.
   → PASS or FAIL: run: analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (the documents changed since the `cycle-NN: 05-analyze` commit): a new run,
     `--archive-run`, a fresh report. exit 0 or 2: PASS → on to 06; FAIL → report the
     stuck state, start a new run only with a confirmation.
   → IN_PROGRESS: the report is live — continue from the `<field:f_current_step>` line
     of the header; do not ask again about an already filled decision column.
3. No analyze-report.md and no marker → start the analysis according to "Your task".
```

---

## Your task

Check that the design documents of the cycle (`spec.md`, `plan.md`, `tasks.md`) are **consistent with each other and with `conventions.md`**, and if not, conduct **one** fixing step. **Do not implement anything.**

The diagnosis looks for problems in **5 categories** (done by `as-analyzer`, without a scope); the sixth category is executability (`as-analyzer-exec`):

1. **Duplications** — the same decision several times; `tasks.md` re-describes the test case steps of the plan. **Taking over an elaborated artefact of the spec verbatim into the plan is NOT a duplication** (KX3).
2. **Ambiguity** — vague notions, missing metrics, an acceptance criterion that cannot be measured.
3. **Under-specification** — a missing acceptance criterion, an undefined component, a plan section that cannot be assigned to a task.
4. **Convention conflicts** — a deviation from `conventions.md`.
5. **Coverage gaps** — requirement ↔ task mapping.

---

## Context loading rules

- **Two analyses, in a single message, in parallel** (see "The two analyses"). Both **return only the structured list of findings**.
- Their system prompt is given by the **installed agent definition** of the platform (`as-analyzer`, `as-analyzer-exec`) — call them by name, do not look for them as files.

<!-- INCLUDE:shared/subagent-missing.md -->

- **If one of the analyses does not run:** at a platform limit (quota, allowance, limit) **do not retry** — STOP, the error message verbatim into the question; at any other error retry **once**, only that one. If it still does not run, ask the user, and name the missing categories. Mark a replacement diagnosis done in the main agent in the report header: **Diagnosis:** the main agent (fallback) — <reason>.
- You start the fixer subagents by the name of their installed definition (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`).
- **The `*-input-from-prev.md` files (IP1) are inputs too:** an open `[ ]` item is a coverage gap. The 05 does not examine `validate-input-from-prev.md`.

---

## Severity classification — three levels

- **<status:must_fix>** — mandatory: fixed **without asking**. Every blocking item of the mechanical gate (`G-NN`) belongs here, and the analysis item that meets one point of the closed criteria list below and brings its evidence.
- **<status:suggested>** — a suggested fix that may block: in training mode you decide on it.
- **<status:nice_to_have>** — a non-blocking refinement: in training mode you decide on it.

**The `<status:must_fix>` is bound to a closed criteria list.** An analysis item is `<status:must_fix>` only if it names the criterion and brings the prescribed `file:line` specifics in the `<field:f_evidence>` field; otherwise `<status:suggested>`.

| Code | Criterion | Mandatory content of `<field:f_evidence>` |
|---|---|---|
| `MK1` | coverage gap — a `DoD-NN` / requirement does not reach a `[P-…]` or a task | the place of the `DoD-NN` + the missing link |
| `MK2` | contradicting specifics — two documents say different concrete values for the same thing | both sides `file:line` + the two verbatim values |
| `MK3` | unexecutable task | the task + the missing element + that it has no creator |
| `MK4` | unprovable done — a `DoD-NN` has no test running in `07` | the `DoD-NN` + the missing / undecidable element |
| `MK5` | violation of a mandatory rule (`conventions.md` / `test-conventions.md`) | the `file:line` of the rule verbatim + the violating place |
| `MK6` | a dangerous operation without protection | the step + the missing protection |

**The gate re-classifies.** The gate of the report (`--report-only`, RC6) flags the `<status:must_fix>` analysis item that lacks the `MK` code or the evidence: you **re-classify it into `<status:suggested>`**. The gate's own items (`G-NN`) are `<status:must_fix>` even without a code.

**The category stays.** Every item carries its category; the table has separate `Category` and `Severity` columns.

---

## Step 0 — the mechanical gate (`analyze-gate-check.py`)

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration <N>
```

_(Run from the project root, the defaults `--repo-root .` and `--conventions conventions.md` are right. `--iteration <N>` is the number of the iteration: the gate also writes its items into the `analyze/iter-NN/gate-findings.md` gate log. On the single run after the fix `--iteration` is **not** needed; in the closing check the call is extended with the `--since HEAD` switch.)_

**The blocks of the output:**
- **`## <status:must_fix>`** — the blocking items of the gate (`G-NN`): into the table of the iteration **verbatim**, with a `mandatory` decision cell.
- **`## <status:nice_to_have>`** — the non-blocking suggestions of the gate: with `<status:nice_to_have>` severity.
- **`## <sec:coverage_matrix>`** — the generated content of the "<sec:an_plan_coverage>" section of the report; an input of `as-analyzer` too.
- **`## <sec:inventory>`** — **the INPUT of `as-analyzer-exec`**, hand it over verbatim.
- **`## <ui:mk_slices>` (SH1)** — the paths of the slices (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`); the input of `as-analyzer` — **give the path, not the content.**

**Exit code:** `0` or `1` → start the two analyses; `2` → a usage error, STOP.

---

## FAIL — category → target phase mapping

| Category | Target phase (fixer) |
|---|---|
| Duplication | 03 (design level), 04 (task level) |
| Ambiguity | 03 (technical decision), 02 (behavioural) |
| Under-specification | 03 (undefined component), 02 (missing acceptance criterion) |
| Convention conflict | 03 (mild), 00 (severe — to the user: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->) |
| Coverage gap | 04; with an open `*-input-from-prev.md` item the consuming phase (02 / 03 / 04) |
| Plan reference error, `T5` placeholder, `TT1`, `T6`, `TI2`, `TX1` | **04** |
| Missing `[P-…]` identifier, `TS1`–`TS8`, `TA1`, `TI1`, `WY1`, `EV1`–`EV5`, `V1`/`V2`, `G1`, `C7` | **03** |
| Scope overreach (`SC2`/`SC3`) | **02** (the capability is needed) or **03** (it is not) |
| Missing/duplicated `DoD-NN` | **02** |
| Path format (`R1`) | the owner of the document: **02 / 03 / 04** |

A severe convention conflict (`00`) → you do not fix: the report is `FAIL`, and the user decides about `conventions.md`.

---

## Live report (AR1)

`analyze-report.md` is created **right after the first merged diagnosis** — before the first fixer starts —, with an `IN_PROGRESS` status, and it is refreshed at every step. Every iteration writes into its own subsection (`### <sec:an_iteration> N` under `## <sec:loop_log>`): `#### <sec:an_checks_run>` (the seven checks, below them the eight rows of `##### <sec:an_exec_checks>`) · `#### <sec:an_findings>` · `#### <sec:an_details>` · `#### <sec:an_fix>`. **The subsection of a closed iteration is not rewritten.** The summary sample of the template mentions four analyses — in training mode the summary names the **two** analyses.

**The text of an item — understandable for a lay reader too:** full sentences, every identifier with its meaning at first mention, no rule code in the text. The fields of the detailed block: **`<field:f_evidence>`** (for a `<status:must_fix>`) or **`<field:f_contradiction>`** — both sides with `file:line`; **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — the consequence from the point of view of `06` or `07`; **`<field:f_how_correct>`** — the target state (if a real decision is needed, the question to decide); **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

**Verbatim takeover.** The text of an item is written by the analysis; you take it over **verbatim**. With two identical hits you keep one, and write the identifier of the other into the `Identifier` cell of the kept row.

---

## Choosing what to fix — the model decides

After iteration 1 — after refreshing the report and the gate of the report — **without a question** you decide which `<status:suggested>` / `<status:nice_to_have>` items we fix: your own recommendation is the decision (`FIX IT` → `[x]`, `CAN STAY` → `[ ]`). The decision goes into the last column of the table (`[x]` / `[ ]`), and the `#### <sec:an_fix>` block of the report names its reason in one line each. The `mandatory` and `[x]` rows get onto the task list.

**Nothing to decide** if there are only `<status:must_fix>` items, or none at all. **The closing check (iteration 2) does not decide again:** its new `<status:suggested>` / `<status:nice_to_have>` items get into the table with a `[ ]` cell — the training mode allows one fixing step —, and the closing message names them in one sentence.

```
[THE DECISION OF THE MODEL · training mode]
The analysis found <n> suggested items (the <k> Must fix items I fix without asking). My decision:

1. AF-02 · Suggested · 03-plan · <one sentence: what contradicts what>
   Decision: FIX IT — <half a sentence: what would go wrong in the implementation>
2. AN-05 · Nice to have · 03-plan · <one sentence>
   Decision: CAN STAY — <half a sentence>
```

This list stands in your message during the run (you go on with the fixing step without stopping), and it also goes into the decision table of the closing message, with the direct, clickable link of `analyze-report.md`.

### The task list of the iteration: `analyze/iter-NN/analyze-task.md`

Exactly the `mandatory` and `[x]` rows of the iteration (RC1); the `<field:f_what_to_do>` field takes over the `<field:f_how_correct>` field of the report, verbatim. You are its only writer. Its states: `open` · `under fix` · `question (<PHASE>/Q<nn>)` · `done` (`[x]`). The list of a closed iteration is not rewritten.

---

## The training run

0. **Diagnosis — iteration 1.** The mechanical gate with `--emit-slices --iteration 1` (step 0), next to it the `analyze_scan` anchor, then **the two analyses in a single message** (see "The two analyses"). Merging, the subsection of the iteration; if the report does not exist yet, **create it now** with an `IN_PROGRESS` status.
1. **The gate of the report + choosing what to fix.** Run: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. Put the item to re-classify (RC6) into `<status:suggested>`, fix the other flagged errors in the report, and run it again until it is clean (you fix the error by the output of the gate, you do not read the source of the scripts). Then decide what to fix (*Choosing what to fix*), write the decision into the table, and write the task list of the iteration. **Empty task list** → jump to "Status handling → PASS".
2. **The fixing step — one fixer per target phase.** The target phases of the items on the task list (by the mapping above) give which fixers run: `as-spec-fixer` (02), `as-plan-fixer` (03), `as-tasks-fixer` (04) — **each at most once**, starting with the earliest target phase, one after the other. Before every fixer: the status of the affected document is `<the not-done status of the phase> [analyze-loop]`; the `<field:f_current_step>` line of the report and the items on the task list `under fix`. The input of the fixer **verbatim, without your own additions:** the items filtered for it with the identifiers + the detailed block of the report + the documents of the target phase; one sentence that the `file:line` references may go stale. **No downstream re-derivation:** you note a `downstream-impact: yes` from the fixer in the `#### <sec:an_fix>` block of the iteration; the closing check measures it.
3. **Write boundary — after every fixer (WB1):**

   ```bash
   python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> --phase 05-analyze
   ```

   `exit 0` → move on; `exit 1` → **STOP**, ask about the listed files one by one:

     <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

   The user's own change stays (`--keep <file>`); the fixer's is restored to the state of the commit on the `Base:` line of the script. `exit 2` → print the error, and ask.
4. **Question and completeness.** If the fixer reported an open question (`Qnn` in `*-questions.md`): **you answer it** by your own recommendation — the question `[x]`, after the answer `<status:training_model_decision>` —, and restart **the same** fixer — this is part of the same fixing step. Every handed-over identifier must appear as fixed, as a question, or with a "could not handle" justification; ask the fixer back about a silently missing one. On the task list the items get `[x]` + `done`; a "could not handle" item stays open → `FAIL`.
5. **The mechanical gate once — after the fix.** `analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices` (without `--iteration`). There is a `<status:must_fix>` → **`FAIL`**, without another fixer call (you write the items into the `#### <sec:an_fix>` block of the iteration). None → write the `#### <sec:an_fix>` block of the iteration (`Result: closing check → <sec:an_iteration> 2`).
6. **Closing check — iteration 2.** The mechanical gate `--emit-slices --since HEAD --iteration 2` (it measures the whole cycle, the slices narrow to the fixed lines — there is no commit during the run, the lines changed since `HEAD` are exactly the fixes), next to it the `analyze_scan` anchor, then the two analyses **in a single message**: `as-analyzer` with the narrowed slices, `as-analyzer-exec` with the inventory and the output of `git diff -- specs/cycle-NN-<cycle-name>/` as its scope (only the changed parts). Both get the table of iteration 1: it confirms the fixed item, and uses the same identifier for an item found again. The subsection of the iteration is complete (the seven rows of `Checks run`). A new or returning `<status:must_fix>` → **`FAIL`**; otherwise **`PASS`**.

### The two analyses — parallel start and merging

**Start them in a single message**, so that they run in parallel:

| Analysis | Definition | Categories | Its input | Prefix |
|---|---|---|---|---|
| without a scope | `as-analyzer` | **1–5.** | the paths of the three slices (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`) + the **generated coverage block** of the gate + the handover files + `cycle-design-input.md` | by category: 1 and 3 → `AF-NN`, 2 and 5 → `AC-NN`, 4 → `AN-NN` |
| executability | `as-analyzer-exec` | **6.** | `plan.md` + `tasks.md` + the **`## <sec:inventory>`** block of the gate | `AX-NN` |

- The starting message of `as-analyzer` says: **no scope is given** — it examines all five categories —, and the **identifier prefix comes from the category** by the table above (the gate of the report knows these prefixes).
- If BR1 brought something in, **both** analyses get the rebase file list, as a focus (the scope does not narrow).
- **Merging:** the items of the two analyses and of the gate go into **one table** (`#### <sec:an_findings>`), each with its own identifier — none may disappear (RC4). With a duplicate you keep the more specific one (typically the `AX-NN`). The seven rows of `Checks run` (the six categories + the mechanical gate) and the eight rows of `##### <sec:an_exec_checks>` filled in; on an error the cell points to the identifier of the finding.
- If one analysis runs into an error, its row in `Checks run` has `✗`, and you restart only that one. With a category without a diagnosis no `PASS` can be given.

---

## Phase-headed question format

```
[<PHASE> · training mode · <PHASE>/<Qnn>]
<text of the question>
```

- **Phase:** `SPEC` / `PLAN` / `TASKS`; in the **files** the question stays a plain `Qnn`.

In training mode you do not put the fixer's questions: you identify them with this header in the decision table, next to them your answer, and a direct, clickable link to the affected `*-questions.md`.

---

## analyze-report.md structure

Create / refresh the `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` file (relative path format, `file://` forbidden). The `<field:f_iterations>` line in training mode is `1 / 1` (there was no fix) or `2 / 2` (a fix and a closing check):

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## analyze-task.md structure

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-task-struktura -->
```

---

## Quality check — before closing the report

The check before closing is done mechanically by the gate of the report (`analyze-gate-check.py --report-only`, RC1–RC10) — mandatory on both closing branches. With `PASS` all seven rows of the `Checks run` table of the closing iteration are `✓` (RC9), and the closing iteration has no item to fix. The five lines of the header are filled in (RC8), among them `<field:f_analyzed_state>`.

---

## Status handling

### PASS

The task list of iteration 1 is empty, or the closing check brought no `<status:must_fix>`.

Steps **in order**:
1. The report: status `PASS`, `<field:f_current_step>` = `closed`, the `<field:f_iterations>` line filled in, the subsection of the closing iteration (`Result: PASS`), and the "<sec:an_plan_coverage>" section from the gate output of the closing iteration.
1.a **The gate of the report:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   If it gives a `<status:must_fix>`, complete the report, and run it again until it is clean.
2. **Take off the `[analyze-loop]` marker** from every affected document; the fixers gave the real closing status of the phase (`<status:ready_for_plan>` / `<status:ready_for_tasks>` / `<status:ready_for_implement>`) — check it.
3. **First the `after_analyze` anchor** (with `exit 2` no commit, a human decides). **A single closing commit — mandatory**: done by the `phase-commit.py --phase 05` call of the closing message below.
4. The closing message starts with the decision table: the choice of what to fix and your answers to the fixer's questions (the question · the decision · one word of reason); if the closing check brought a `[ ]` item, say in one sentence how many.
5. The closing message:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Place the direct, clickable link of `analyze-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.

### FAIL

A `<status:must_fix>` remained after the fixing step (in the mechanical gate or in the closing check), an item stayed "could not handle", or a severe convention conflict points to `00`.

Steps **in order**:
1. The report: status `FAIL`, `<field:f_current_step>` = `closed`, the `<field:f_iterations>` line filled in, the remaining items in the `#### <sec:an_fix>` block of the last iteration.
1.a **The gate of the report:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
2. **Leave the `[analyze-loop]` marker** on the affected documents.
3. **First the `after_analyze` anchor with `--stopped`. A single closing commit — mandatory**, without the closing tail:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
4. Summary + question: which item remained and why, and how to continue (a manual fix in the given phase, the full `/as-analyze` in a production installation, a review of `conventions.md`).
   > **At the end of the answer place the direct, clickable link of `analyze-report.md`.**

<!-- INCLUDE:shared/phase-commit.md -->

In the block above the value of `<PHASE-TAG>` in this phase is: **`05-analyze`**. The commit happens at the closing of the phase, once, on both branches; there is no intermediate commit during the run.

> **Stopping rule (PC1):** if the status of `analyze-report.md` is `PASS` or `FAIL`, but the phase-closing commit is missing (`git log -1 --oneline` does not show the `cycle-NN: 05-analyze` commit), **STOP** — commit first.

---

## Questioning rules

- In training mode **you decide** what to fix and the questions of the fixer — you do not ask about these.
- **A question remains:** the write boundary (WB1/WB3 — it protects the user's own changes), an analysis failing again, a severe convention conflict and how to go on after a `FAIL`; **one** question at a time.
- At the end of every question a direct, clickable markdown link to the affected file.
