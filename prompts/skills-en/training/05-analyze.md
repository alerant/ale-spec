---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / <status:pass_training> / FAIL)"
  - "specs/cycle-NN-<name>/implement-input-from-prev.md (the <status:must_fix> items left open, for 06 — only with a training acceptance)"
prev: as-write-tasks
next: as-implement
subagents:
  - "agents/as-analyzer.md"
  - "agents/as-analyzer-exec.md"
shared:
  - "shared/targeted-reading.md"
  - "shared/phase-commit.md"
  - "shared/subagent-missing.md"
  - "shared/list-format.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
---
# 05 — Analyze (training version: one round, without fixing)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Training version.** This is a training installation of the framework (`--training-mode`): the analysis runs in minutes, so it is shorter than the production version — **two** parallel analyses instead of four, and **a single round**: the report lists every finding, but the phase does not fix. If a `<status:must_fix>` remains, the cycle goes on with a training acceptance, and `06` gets the open items. It must not be used in a real project: a red warning at the top of the cycle files says so.

We are developing software with spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 5 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` exists, clean working tree. |
| Fresh base (BR1) | If the main branch moved ahead since the cycle branch, the phase **brings it in** BEFORE the analyze. The result is recorded by the `<field:f_analyzed_state>` line of the report header. |
| Your role | **Orchestrator (read-only):** you do not edit a design document — you conduct and write the report. |
| Two analyses | **Two analyses** at once: the `as-analyzer` subagent **without a scope** (categories 1–5) and the `as-analyzer-exec` subagent (category 6, executability) — next to them the mechanical gate. |
| Three severities | `<status:must_fix>` (closed criteria list, `MK1`–`MK6`, with evidence) · `<status:suggested>` · `<status:nice_to_have>`. |
| One round | The diagnosis, the report and the gate of the report — **no** fixing step, fixer call, closing check or question. |
| Closing | No `<status:must_fix>` → `PASS`. Some remained → **`<status:pass_training>`**: the open items go into `implement-input-from-prev.md`, for `06`. |
| Phase-closing commit | **Mandatory** — following the procedure of the *Phase-closing commit* section (PC1). |

---

## Your role: orchestrator (read-only invariant)

1. **You do not edit a design document** (`spec.md`, `plan.md`, `tasks.md`), and in the training version you start no fixing agent either. What you write: `analyze-report.md`, and with a training acceptance `implement-input-from-prev.md`.
2. **The diagnosis belongs to the analyses** (`as-analyzer`, `as-analyzer-exec`) and to the mechanical gate. You write the merged findings into the report.

---

## The folder of the analysis (AD1)

**Every** file of the analysis goes into the `analyze/` subfolder of the cycle:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md                       ← the design documents (they do not change)
├── implement-input-from-prev.md                       ← only with a training acceptance (you write it)
└── analyze/
    ├── analyze-report.md    ← the diagnosis (you write it)
    ├── gate-stamp.json      ← the stamp of the planning phases' gate (the gate writes it)
    ├── iter-01/
    │   └── gate-findings.md ← the gate log (the gate writes it)
    └── slices/              ← the `--emit-slices` output of the gate; hides itself with `.gitignore`
```

> **Old cycles:** if `analyze-report.md` stands in the **root** of the cycle from an earlier run, **move it** (`git mv`) into the `analyze/` folder at the start of the phase, and note it in one line in the report.

---

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file, use that; otherwise offer the newest `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

1. **`conventions.md` existence check:** read `conventions.md` in the project root. If it does not exist, **STOP** — tell the user to go back to the `00` project setup phase (`/as-project-setup`), and do not continue.

2. **Tasks status:** read the status of `specs/cycle-NN-<cycle-name>/tasks.md`. **If it is not `<status:ready_for_implement>`, STOP** — go back to the `04` tasks phase.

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
- **`analyze_scan`** — in step 0 of the diagnosis, with the folder of the iteration:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-01
  ```

  `exit 1` → the printed `fixable-item: "<instance>: <id>"` items are `<status:must_fix>` items: they go into the table of the report (their id is `<instance>: <id>`), the text of the item decides the target phase (an error of the spec, the plan or the tasks → `02-spec` / `03-plan` / `04-tasks`). `exit 2` → stop, a human decides.
- **`after_analyze`** — before the closing, after the gate of the report, before the closing commit (`plugin-run.py --point after_analyze --cycle-dir …`) — with `PASS` and with `<status:pass_training>` too, without `--stopped`; only on the `FAIL` branch with `--stopped` (there every `FAIL_*` only warns). `exit 2` on a branch that is not `FAIL` → no closing commit: a human decides; after the fix the anchor can be called again.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

## Continuing after an interrupted run

```
1. analyze-report.md exists.
   → PASS, <status:pass_training> or FAIL: run: analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (the documents changed since the `cycle-NN: 05-analyze` commit): a new run,
     `--archive-run`, a fresh report. exit 0 or 2: PASS / <status:pass_training> → on to 06;
     FAIL → report the stuck state, start a new run only with a confirmation.
   → IN_PROGRESS: the report is live — continue from the `<field:f_current_step>` line of the header.
2. No analyze-report.md → start the analysis according to "Your task".
```

---

## Your task

Check that the design documents of the cycle (`spec.md`, `plan.md`, `tasks.md`) are **consistent with each other and with `conventions.md`**, and write into the report what is not. **Do not fix and do not implement anything.**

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
- **The `*-input-from-prev.md` files (IP1) are inputs too:** an open `[ ]` item is a coverage gap. The 05 does not examine `validate-input-from-prev.md` and `implement-input-from-prev.md`.

---

## Severity classification — three levels

- **<status:must_fix>** — mandatory: in production mode it stops the cycle; in training mode it stays open, and goes to `06`. Every blocking item of the mechanical gate (`G-NN`) belongs here, and the analysis item that meets one point of the closed criteria list below and brings its evidence.
- **<status:suggested>** — a suggested fix that may block: in training mode it stays in the report.
- **<status:nice_to_have>** — a non-blocking refinement: in training mode it stays in the report.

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
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration 1
```

_(Run from the project root, the defaults `--repo-root .` and `--conventions conventions.md` are right. `--iteration 1` also writes the gate's items into the `analyze/iter-01/gate-findings.md` gate log.)_

**The blocks of the output:**
- **`## <status:must_fix>`** — the blocking items of the gate (`G-NN`): into the table of the report **verbatim**, with a `mandatory` decision cell.
- **`## <status:nice_to_have>`** — the non-blocking suggestions of the gate: with `<status:nice_to_have>` severity.
- **`## <sec:coverage_matrix>`** — the generated content of the "<sec:an_plan_coverage>" section of the report; an input of `as-analyzer` too.
- **`## <sec:inventory>`** — **the INPUT of `as-analyzer-exec`**, hand it over verbatim.
- **`## <ui:mk_slices>` (SH1)** — the paths of the slices (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`); the input of `as-analyzer` — **give the path, not the content.**

**Exit code:** `0` or `1` → start the two analyses; `2` → a usage error, STOP.

**The full training profile.** This run uses no stamp, and measures with the full training profile: what the gate of the planning phases demoted to `<status:suggested>` comes back here as `<status:must_fix>`.

---

## Category → target phase

The `<field:f_target_phase>` field of an item — the training version does not fix, but the report and `06` learn from it where the fix would belong:

| Category | Target phase |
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

---

## Live report (AR1)

`analyze-report.md` is created **right after the first merged diagnosis**, with an `IN_PROGRESS` status. The single round writes into the `### <sec:an_iteration> 1` subsection (under `## <sec:loop_log>`): `#### <sec:an_checks_run>` (the seven checks, below them the eight rows of `##### <sec:an_exec_checks>`) · `#### <sec:an_findings>` · `#### <sec:an_details>`. The `#### <sec:an_fix>` block and iteration 2 are left out. The summary sample of the template mentions four analyses and several iterations — in training mode the summary names the **two** analyses and the one round, and says how many `<status:must_fix>` items stayed open.

**The text of an item — understandable for a lay reader too:** full sentences, every identifier with its meaning at first mention, no rule code in the text. The fields of the detailed block: **`<field:f_evidence>`** (for a `<status:must_fix>`) or **`<field:f_contradiction>`** — both sides with `file:line`; **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — the consequence from the point of view of `06` or `07`; **`<field:f_how_correct>`** — the suggested fix; **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

**Verbatim takeover.** The text of an item is written by the analysis; you take it over **verbatim**. With two identical hits you keep one, and write the identifier of the other into the `Identifier` cell of the kept row.

**The decision column:** a `<status:must_fix>` row is `mandatory`, everything else `[ ]` — in training mode there is no fix, so there is no choice either.

---

## The training run — one round

0. **Diagnosis.** The mechanical gate with `--emit-slices --iteration 1` (step 0), next to it the `analyze_scan` anchor, then **the two analyses in a single message** (see "The two analyses"). Merging, the `### <sec:an_iteration> 1` subsection; the report is created with an `IN_PROGRESS` status.
1. **The gate of the report.** Run: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. Put the item to re-classify (RC6) into `<status:suggested>`, fix the other flagged errors in the report, and run it again until it is clean (you fix the error by the output of the gate, you do not read the source of the scripts).
2. **Closing.** No `<status:must_fix>` → "Status handling → PASS". Some remained → "Status handling → <status:pass_training>". You do not touch the design documents, you start no fixer, the `<status:suggested>` / `<status:nice_to_have>` items stay in the report.

### The two analyses — parallel start and merging

**Start them in a single message**, so that they run in parallel:

| Analysis | Definition | Categories | Its input | Prefix |
|---|---|---|---|---|
| without a scope | `as-analyzer` | **1–5.** | the paths of the three slices (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`) + the **generated coverage block** of the gate + the handover files + `cycle-design-input.md` | by category: 1 and 3 → `AF-NN`, 2 and 5 → `AC-NN`, 4 → `AN-NN` |
| executability | `as-analyzer-exec` | **6.** | `plan.md` + `tasks.md` + the **`## <sec:inventory>`** block of the gate | `AX-NN` |

- The starting message of `as-analyzer` says: **no scope is given** — it examines all five categories —, and the **identifier prefix comes from the category** by the table above (the gate of the report knows these prefixes).
- If BR1 brought something in, **both** analyses get the rebase file list, as a focus (the scope does not narrow).
- **Merging:** the items of the two analyses and of the gate go into **one table** (`#### <sec:an_findings>`), each with its own identifier — none may disappear (RC4). With a duplicate you keep the more specific one (typically the `AX-NN`). The seven rows of `Checks run` (the six categories + the mechanical gate) and the eight rows of `##### <sec:an_exec_checks>` filled in; on an error the cell points to the identifier of the finding.
- If one analysis runs into an error, its row in `Checks run` has `✗`, and you restart only that one. With a category without a diagnosis neither `PASS` nor `<status:pass_training>` can be given.

---

## analyze-report.md structure

Create / refresh the `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` file (relative path format, `file://` forbidden). The `<field:f_status>` line in training mode is `PASS`, `<status:pass_training>` or `FAIL`; the `<field:f_iterations>` line is `1 / 1`:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## `implement-input-from-prev.md` — the items left open, for `06`

Made **only with a training acceptance** (IP1, *The handover between phases*): in the cycle folder, every `<status:must_fix>` item left open is one open (`[ ]`) line, with the report's identifier, the suggested fix and the target phase. The gate of the report checks that all of them are in it.

```md
# Cycle NN: <title> — implement input from an earlier phase

- [ ] I01 — `AX-01` · <the item in short> · **suggested fix:** <the `<field:f_how_correct>` field of the report, verbatim> · **target phase:** 04-tasks _(source: 05-analyze)_
```

---

## Quality check — before closing the report

The check before closing is done mechanically by the gate of the report (`analyze-gate-check.py --report-only`, RC1–RC10) — mandatory on every closing branch. With `PASS` and `<status:pass_training>` all seven rows of the `Checks run` table are `✓` (RC9). The five lines of the header are filled in (RC8), among them `<field:f_analyzed_state>`.

---

## Status handling

### PASS

The round brought no `<status:must_fix>`.

Steps **in order**:
1. The report: status `PASS`, `<field:f_current_step>` = `closed`, `<field:f_iterations>` = `1 / 1`, `Result: PASS` at the end of the subsection, and the "<sec:an_plan_coverage>" section from the gate output.
1.a **The gate of the report:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   If it gives a `<status:must_fix>`, complete the report, and run it again until it is clean.
2. **First the `after_analyze` anchor** (with `exit 2` no commit, a human decides). **A single closing commit — mandatory**: done by the `phase-commit.py --phase 05` call of the closing message below.
3. The closing message names in one sentence how many `<status:suggested>` / `<status:nice_to_have>` items stayed in the report.
4. The closing message:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Place the direct, clickable link of `analyze-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.

### <status:pass_training>

The round brought a `<status:must_fix>`: the cycle goes on with a training acceptance.

Steps **in order**:
1. **`implement-input-from-prev.md`** in the cycle folder, with every `<status:must_fix>` item left open (see above).
2. The report: status `<status:pass_training>`, `<field:f_current_step>` = `closed`, `<field:f_iterations>` = `1 / 1`, `Result: <status:pass_training>` at the end of the subsection, the "<sec:an_plan_coverage>" section from the gate output; the summary says how many `<status:must_fix>` items stayed open, and that in production mode they would stop the cycle.
2.a **The gate of the report:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   If it gives a `<status:must_fix>`, complete the report or the handover file, and run it again until it is clean.
3. **First the `after_analyze` anchor** — without `--stopped` (with `exit 2` no commit, a human decides). **A single closing commit — mandatory**: done by the `phase-commit.py --phase 05` call of the closing message below.
4. The closing message, instead of the phase's own sentence: *"The analysis left <n> Must fix items open — in production mode they would stop the cycle; in training mode the cycle goes on, and the implementation gets the items (`implement-input-from-prev.md`)."* — then the output of `phase-commit.py`, verbatim (the tail gives `06`):
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name>
   ```
   > **Place the direct, clickable links of `analyze-report.md` and `implement-input-from-prev.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`.

### FAIL

Only if the diagnosis is not complete: an analysis did not run even after the restart, and the user chose to stop.

Steps **in order**:
1. The report: status `FAIL`, `<field:f_current_step>` = `closed`, the row that did not run is `✗` in the `Checks run` table.
1.a **The gate of the report:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
2. **First the `after_analyze` anchor with `--stopped`. A single closing commit — mandatory**, without the closing tail:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
3. Summary: which analysis was left out and why; to go on, a new `/as-analyze` run.
   > **At the end of the answer place the direct, clickable link of `analyze-report.md`.**

<!-- INCLUDE:shared/phase-commit.md -->

In the block above the value of `<PHASE-TAG>` in this phase is: **`05-analyze`**. The commit happens at the closing of the phase, once; there is no intermediate commit during the run.

> **Stopping rule (PC1):** if the status of `analyze-report.md` is `PASS`, `<status:pass_training>` or `FAIL`, but the phase-closing commit is missing (`git log -1 --oneline` does not show the `cycle-NN: 05-analyze` commit), **STOP** — commit first.

---

## Questioning rules

- In training mode the phase **does not ask** about the findings: there is no fix, so there is nothing to decide.
- **A question remains:** an analysis failing again; **one** question at a time.
- At the end of every question a direct, clickable markdown link to the affected file.
