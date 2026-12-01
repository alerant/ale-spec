---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / FAIL)"
  - "specs/cycle-NN-<name>/analyze/iter-NN/analyze-task.md (per iteration: the mandatory fixes and what the user asked for)"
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
# 05 — Analyze (cross-phase consistency check + self-healing loop)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable subunit of the complete implementation.

This is **phase 5 (0–9)** of the process: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` exists, a clean working tree. |
| A fresh base (BR1) | If the main branch has moved ahead since the branch of the cycle, the phase **brings it in** (rebase / merge according to the push state) BEFORE the analyze — otherwise it would analyze an outdated tree. If it has not moved ahead, it does not touch the history. The `<field:f_analyzed_state>` line of the report header records the result. |
| Your role | **Orchestrator (read-only):** you yourself do not edit a design document — you orchestrate, write the report, ask, and switch statuses. |
| Iteration | One iteration = **one diagnosis + the decision of the user + the fix**. Every re-analysis opens a new iteration; `max X = 3` counts these. |
| Mechanical gate | Before every diagnosis `analyze-gate-check.py --emit-slices --iteration N`: the items of the gate come with a `G-NN` identifier (the blocking ones are `<status:must_fix>`, the rest `<status:nice_to_have>`), its `## <sec:inventory>` block is the input of `as-analyzer-exec` (AG3), and `--emit-slices` cuts out the slice of the three semantic analyses (SH1). |
| Four analyses | Every iteration runs **four analyses** at the same time: the `as-analyzer` subagent three times (`s1-dup-underspec` = duplication and under-specification, `s2-coverage` = ambiguity and coverage, `s3-conventions` = convention conflict), plus the `as-analyzer-exec` subagent (executability) — you merge the four lists and that of the gate. |
| Three severities | `<status:must_fix>` (a closed list of criteria, `MK1`–`MK6`, with evidence — the loop fixes it without asking) · `<status:suggested>` (suggested, may block) · `<status:nice_to_have>` (a non-blocking refinement). The labels are not translated. |
| The decision of the user | After every diagnosis the user decides **only about the `<status:suggested>` and `<status:nice_to_have>` items**, in one message, with your recommendation. The decision goes into the last column of the table of the report, and it does not change afterwards. |
| Live report (AR1) | `analyze-report.md` is created **right after the first diagnosis** with an `IN_PROGRESS` status; every iteration gets its own subsection under `## <sec:loop_log>` (`Checks run` · findings table · details · fix). A closed iteration is not rewritten. The gate of the report (`analyze-gate-check.py --report-only`) runs after the table of every iteration and at the closing. |
| The task list of the iteration | `analyze/iter-NN/analyze-task.md`: exactly the `mandatory` and `[x]` rows of the iteration. The fixers get work **exclusively** from it; within an iteration the loop does not ask — it works through the list. |
| Analysis folder (AD1) | **Every** file of the analysis lives in the `specs/cycle-NN-<cycle-name>/analyze/` subfolder: `analyze-report.md`, `iter-NN/` (task list + gate record), `slices/`. |
| Fixer subagents | The fixing is done by the `agents/{spec,plan,tasks}-fixer.md` wrappers (= the Fix mode of phases 02/03/04); they write the design documents, and before returning they **run the mechanical gate themselves** (GS1). If every item to fix is local, the fixers start **in a single message, in parallel** (LF1). |
| FAIL | **Self-healing loop:** the earliest affected target phase → fixer subagent → downstream re-derivation (`02→03→04`) → re-analysis (a new iteration), until PASS — at most `max X = 3` iterations. |
| An error that comes back even after two fixes | If the fixer fixed an item in two consecutive iterations, and the analysis found it again both times, the cell of the table is "your decision needed": the loop stops, and you ask the user. |
| Question stop | If the fixer reported an open question: the orchestrator (you) asks the user with a `PHASE/Qnn` header, writes in the answer, and restarts the fixer — the loop **continues** (not an error). |
| PASS | The closing iteration brought nothing to fix, and on the task list of every iteration every item is done. On to the 06-implement phase. Commit: a single `cycle-NN: 05-analyze` at the end of the loop. |
| Phase-closing commit | **Mandatory, on every closing branch** (PASS and FAIL alike) — according to the procedure of the *Phase-closing commit* section (PC1). Without a commit the phase is not closed. |

---

## Your role: orchestrator (read-only invariant)

`05-analyze` is an **orchestrating** phase. Keep two things in mind throughout:

1. **You yourself do not edit a design document** (`spec.md`, `plan.md`, `tasks.md`). Every content fix is done by the fixer subagents (= the Fix mode of phases 02/03/04). What you write: `analyze-report.md` and the task lists of the iterations (`analyze/iter-NN/analyze-task.md`); your only direct modification of the design documents is **switching the status field** (putting on and taking off the `[analyze-loop]` marker, see below).
2. **The read-only diagnosis belongs to the analyses** (`as-analyzer` × 3 scopes + `as-analyzer-exec`) and to the mechanical gate. You write the merged findings into the report, ask the user what needs asking, and in case of FAIL you orchestrate the fixing loop.

This way the responsibility of the phase is clean: **diagnosis (analyses + gate) → orchestration (you) → fixing (fixers)**, each in its own place.

---

## The folder of the analysis (AD1)

**Every** file produced during the analysis goes into the `analyze/` subfolder of the cycle — the root of the cycle belongs to the design documents (`spec.md`, `plan.md`, `tasks.md`, `*-questions.md`), not to the by-products of the analysis:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md · *-questions.md      ← the design documents (the fixers write them)
└── analyze/
    ├── analyze-report.md    ← the diagnosis and the audit trail, per iteration (you write it)
    ├── iter-01/
    │   ├── analyze-task.md  ← the task list of the iteration, the work list of the fixers (you write it)
    │   └── gate-findings.md ← the gate record: the items of the gate and the test identifiers that existed in the plan then (the gate writes it)
    ├── iter-02/ …
    └── slices/              ← the `--emit-slices` output of the gate; it hides itself with a `.gitignore`
```

If you need a helper file for the analysis (a note, an intermediate list), it goes **here** too — no analysis file may get into the root of the cycle. The phase-closing `git add specs/cycle-NN-<cycle-name>/` stages the whole subfolder; `slices/` stays out, because it hides itself.

> **Old cycles:** if `analyze-report.md` stands in the **root** of the cycle from an earlier run, **move it** (`git mv`) into the `analyze/` folder at the beginning of the phase, and note it in one line in the report. A report living in two places would confuse the continuation logic (and the gate of `06`) as well.

---

## <field:f_prerequisite>

0. **Identifying the cycle:** if the user gave a cycle/file, use that; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

1. **`conventions.md` existence check:** read `conventions.md` in the root of the project. If it does not exist, **STOP** — tell the user that they should return to the `00` project setup (`/as-project-setup`) phase, and do not continue.

2. **Tasks status:** read the status of `specs/cycle-NN-<cycle-name>/tasks.md`. **If it is not `<status:ready_for_implement>`, STOP** — the task list is not closed yet. Report it, and they should return to the `04` tasks phase. (Exception: if the status bears a `<status:ready_for_implement> [analyze-loop]` marker, an earlier analyze loop was interrupted — see "Continuing after an interrupted run".)

3. **Working-tree check (only with VCS):** run: `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (In a No-VCS project it is skipped.)

4. **🔴 A fresh base (BR1 — only with VCS, conditional):** the value of the analyze comes from measuring the plan against the **actual** code base (anchors `path:line`, the existence of the artifacts being run, plan↔code consistency). If the main branch has moved ahead in the meantime (another cycle got merged, a hotfix arrived), you would be analyzing an outdated tree — the green result is false. Check it:

   ```bash
   git fetch origin
   git log --oneline HEAD..origin/main
   ```

   _In a repo without a remote (local only) work with the local `main` instead of `origin/main`, without `git fetch`. In place of `main` goes the **<field:f_main_branch>** field of the `## <sec:cv_git_conventions>` of `conventions.md`._

   _The command **deliberately contains no `$( )` substitution**: `HEAD..origin/main` yields the same commit set as the `merge-base` form, but several CLIs (e.g. Antigravity/Gemini) do not allow command substitution to be allowlisted for security reasons — such a line would ask for permission on every run._

   - **An empty list** → there is nothing to do, continue. (In the parallel planning window this is the normal case: while the other cycle is not merged, the main branch does not move.)
   - **Not empty** → bring the main branch into the branch of the cycle **BEFORE the analyze**:
     - the branch is **not pushed / there is no PR for it** (`git rev-parse --verify origin/feature/cycle-NN-<cycle-name>` gives an error) → `git rebase origin/main`,
     - the branch **is pushed or a PR is open** → `git merge origin/main` (a rebase would require a force push).

     **Before** bringing it in, note the tip of the branch of the cycle (`PRE=$(git rev-parse HEAD)`). Report in one line what you brought in (`git log --oneline` about the commits brought in) — **do not ask for separate permission**, you are working on the own branch of the cycle, this is not destructive. **A roadmap conflict is not a question:** if `specs/roadmap.md` is among the conflicting files, first run `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — the script merges the three git versions (common ancestor, the cycle branch, the main branch) cycle section by cycle section, and `git add`s the result (during a rebase too; there again at every stopped commit, then `git rebase --continue`). `exit 0` → the roadmap is resolved; `exit 1` → both sides rewrote the same section substantively: STOP, the script names the section. For the other conflicting files the rule is unchanged. **In case of any other conflict, STOP**: list the conflicting files, and ask for a decision; do **not** resolve the generated documents (`docs-generated/`) and `specs/test-conventions.md` by hand — that is the business of `08`.

   - **After bringing it in, produce the REBASE FILE LIST (BR1/a):**
     ```bash
     git diff --name-only "$PRE" HEAD -- . ':(exclude)specs/*'
     ```
     This is the list of the **source, test and config files** that arrived from another cycle/hotfix. If it is not empty, it has to get into the input of **all four analyses** (see *"The four analyses"* → **The rebase file list**). If it is empty (only the `specs/` folders of other cycles came in), there is nothing to do.
     _Hand over a file list, **not the whole diff** — the subagent reads the necessary details itself (AG3)._

   - **The header of the report records the result:** the `<field:f_analyzed_state>` line holds the SHA of the main branch (`git rev-parse origin/main`), the name and the tip of the branch of the cycle (`git rev-parse HEAD`), and whether the fresh main branch had to be brought in. `06` and the merge branch of the cycle end compare it with the state at their own run. The first SHA is the tip of the **main branch**, not that of the cycle branch — the gate of the report (`RC8`) checks that it is part of the history of the main branch. (In a No-VCS project the value of the line is `—`.)

   > **Do not rebase unconditionally.** If the list above is empty, you do **not touch** the history of the branch — the analyze may run several times in the self-healing loop, and a needless rewriting of the history would provoke a force push on a pushed branch.

   **Why here:** this phase is the gate of **base consistency**. This is why the parallel-cycle gate of `06` (PW2) does not prescribe a separate rebase step, but requires that there be a **fresh `05` `PASS`** before `06` — the bringing in is done by `05` itself.

---

## Plugin anchors

At the phase's anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`, with the cycle folder). No bound instance → one line, and go on. The anchors' output (`specs/cycle-NN-<cycle-name>/plugins/<anchor>/`) goes into git with the phase's closing commit. After a stop (`exit 2`), once the fix is done, the anchor can be called again — it runs again.

- **`before_analyze`** — **now**, after the prerequisites, before the work:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_analyze --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  It runs once: a re-entry gets the recorded result. `exit 2` → stop, a human decides: the phase does not start working.
- **`analyze_scan`** — in step 0 of every iteration of the loop (with the diagnosis, next to the mechanical gate), with the iteration's folder:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-NN
  ```

  `exit 1` → the printed `fixable-item: "<instance>: <id>"` items are `<status:must_fix>` items: they go into the report's table and onto the iteration's task list (their id is `<instance>: <id>`), the item's text decides the target phase (an error of the spec, the plan or the tasks → `as-spec-fixer` / `as-plan-fixer` / `as-tasks-fixer`), within the loop's limit (`max X`); if an item fits none of them, stop (a human decides). `exit 2` → stop, a human decides (the FAIL branch).
- **`after_analyze`** — before the closing, after the report's gate: on the PASS branch before the closing commit (`plugin-run.py --point after_analyze --cycle-dir …`); on the FAIL branch with `--stopped` (there every `FAIL_*` only warns). `exit 2` on the PASS branch → no closing commit: a human decides; after the fix the anchor can be called again.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

## Continuing after an interrupted run

**The first diagnosis of the continuation starts WITHOUT a verification list** — you cannot know where the fixing was interrupted, so there is no meaningful "previous iteration". The diagnosis — as always — is full, and the mechanical gate (step 0) runs as well.

The **diagnosis** of the analyze is read-only, but the loop may already have modified the design documents. The continuation is made reconstructable together by the `[analyze-loop]` status marker, the open questions of `*-questions.md`, the open items of the latest `analyze/iter-NN/analyze-task.md` and the iteration subsections of `analyze-report.md`. **The task list of the iteration is the strongest anchor:** what is on it is mandatory or was already asked for by the user — continue it without asking; what the table of the report shows as `[ ]` was not asked for by the user, do not reopen it. Decision tree — **in this order**:

```
1. Does any of the design documents (spec.md / plan.md / tasks.md) bear
   an `[analyze-loop]` status marker?
   → Yes → the loop was interrupted. DO NOT start a new analysis from scratch.
     a/0) Read the latest analyze/iter-NN/analyze-task.md: the open [ ] items
        are the approved work not done yet. Continue with these, WITHOUT a
        new decision question.
     a) Read the latest `### <sec:an_iteration> N` subsection of
        analyze-report.md: where it stopped (the `<field:f_current_step>`
        line of the header tells it too).
     a/1) If an item on the task list is `being fixed`, the run of the fixer
        was interrupted (or the user stopped it): the document may be partly
        edited. Restart the same fixer with the same items — the fixer finds
        the correction already made, and reports it as fixed; the document
        does not have to be restored.
     b) Read the affected *-questions.md: is there an open [ ] question?
        → If yes: the loop stopped at a question stop. Ask the question of
          the user (with a phase header), carry it over, then continue the
          loop in the same iteration.
        → If there is no open question: the fixer finished the fix, but the
          re-derivation or the re-analysis was left out. Continue with the
          downstream re-derivation, then start the next iteration.

2. There is no [analyze-loop] marker, but analyze-report.md exists.
   → If its status is PASS or FAIL: first check whether the documents
     changed since the closing:
       analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (spec/plan/tasks changed since the `cycle-NN: 05-analyze` commit):
       a NEW RUN, without confirmation. `--archive-run` (the existing analyze/
       content goes into analyze/archive/run-NN/, git mv), a fresh report,
       with the folder of the previous run in its header. The gate run of the
       diagnosis is `--emit-slices --since auto`: the mechanical gate runs on
       the WHOLE cycle, the analyzer rounds get only the slice of the changed
       sections; you do not start a round without a change, and if the change
       affects the larger part of a document, the script itself gives full
       slices.
     exit 0 or 2: the two branches below apply.
   → If its status is PASS: the analysis is closed, on to 06.
   → If its status is FAIL and there is no marker anywhere: the loop closed
     by giving up at max X (see the last iteration of the report). Tell the
     user about the stuck state — do not start a new loop automatically
     without confirmation.
   → If its status is IN_PROGRESS: the report is LIVE (AR1), not faulty — the
     items in it are real, only the loop did not run through. DO NOT discard
     it and do not overwrite it: read from the `<field:f_current_step>` line
     of the header and from the subsection of the latest iteration where it
     stopped, and continue from there. If the last column of the table of the
     iteration is filled in, the user has already decided: do not ask again.
   → If the report seems interrupted (the `Checks run` table of the latest
     iteration is incomplete), its status is NOT IN_PROGRESS, and there is no
     marker: delete the partial report, and start the analysis from scratch.

3. There is no analyze-report.md and no marker.
   → Start the analysis according to "Your task".
```

---

## Your task

Check that the design documents of the cycle (`spec.md`, `plan.md`, `tasks.md`) are **consistent with each other and with `conventions.md`** before the implementation begins — and if they are not, **orchestrate their fixing** in a self-healing loop until they become consistent.

**Do not implement anything.** This is the sanity check (and if needed, the fixing loop) before the implementation.

The diagnosis looks for problems in **5 categories** (done by the three semantic `as-analyzer` analyses, distributed by scope — see "The four analyses"), the sixth category is executability (`as-analyzer-exec`):

1. **Duplications** — the same decision several times within the plan; `tasks.md` describes the test-case steps of the plan again; a redundant task. **Taking over an elaborated artifact of the spec into the plan verbatim is NOT duplication** (KX3) — that is the mandatory self-containedness.
2. **Ambiguity** — vague notions, missing metrics, an unmeasurable acceptance criterion.
3. **Under-specification** — a missing acceptance criterion, an undefined component, a plan section that cannot be assigned to a task, an error-handling DoD item that does not state the end result of an error of the secondary operation (a cleanup, a release).
4. **Convention conflicts** — a deviation from `conventions.md` (tech stack, naming, test tool, merge strategy, structure).
5. **Coverage gaps** — the mapping of requirement ↔ task: is there a spec requirement to which no task belongs, or a task that cannot be traced back to the plan.

---

## Context loading rules

- The cross-examination requires reading many files together — **starting all four analyses is mandatory, in a single message, in parallel** (E/SH1): the `as-analyzer` subagent three times (per scope `s1-dup-underspec` = categories 1+3, `s2-coverage` = 2+5, `s3-conventions` = 4) and the `as-analyzer-exec` subagent once (category 6). Each of them **returns exclusively the structured findings list** (the raw file content does not load the main context).
- Their system prompt is given by the **installed agent definition** of the platform (`as-analyzer`, `as-analyzer-exec`) — call them by these names, do not look for them as files in the project. The three semantic analyses use **the same `as-analyzer` definition**; the difference is the scope, which you give in the starting message.

<!-- INCLUDE:shared/subagent-missing.md -->

- **Hand over the corresponding part of the output of the gate to every analysis, verbatim:**
  - `as-analyzer-exec` → the **`## <sec:inventory>`** (`<status:mk_artifact>` / `<status:mk_anchor>` / `<status:mk_tone_suspect>` / `<status:mk_test_promise>` / `<status:mk_destructive>`, AG3): this replaces the repo and document exploration, which was the main cost of category 6;
  - `s2-coverage` → the **`## <sec:coverage_matrix>`** (AG4): the `DoD-NN → [P-…] → task` chain ready-made, so that it does not derive it again;
  - **all three semantic analyses** → the **path of their own slice** (`analyze/slices/<scope>.md`, SH1) **and the name of their scope**. Give the path, **not the content of the slice**: the whole point of the slicing is that the text of the quartet does not reach the subagent through the main context.
- You merge the output of the four analyses (see "The four analyses"), and write the subsection of the iteration based on that.

  > **🔴 If one of the analyses does not run, or does not give a findings list:** **do not silently carry out the cross-examination yourself** — the whole value of the phase is that the diagnosis is **independent** of the orchestrator. The **type of the error** decides what to do — do not deliberate, look at the text of the error message:
  > - **A platform limit** (the text mentions a quota/allowance/limit — e.g. "usage limit", "quota exceeded", "reached its usage limit", or an allowance reset date): **do NOT retry.** The second call runs deterministically into the same thing. Jump straight to the STOP + human branch, and **copy the error message verbatim** into the question (together with the reset date) — the decision (an admin permission, waiting for the reset, another model pool) belongs to the user.
  > - **Every other error** (a timeout, a one-off crash, an empty answer): retry **once**. If only **one** of the analyses failed, restart **only that one** — do not discard the findings lists of the other three.
  >
  > If it cannot be run even so: **STOP + human** — ask whether I should retry it, or carry out the missing categories directly in the main agent according to the aspects of `as-analyzer` / `as-analyzer-exec`. **Name the scope** of the missing analysis in the question (which categories were left without a diagnosis).
  >
  > **If you go down the fallback branch, marking the origin of the diagnosis is MANDATORY.** The main agent works on a different model and in a narrower context than the subagent, and on top of that it is the orchestrator itself — so the diagnosis **loses its independence**, and is systematically a weaker finding set. One line should go into the header of `analyze-report.md`: **Diagnosis:** the main agent (fallback) — <subagent> could not be run: <reason>. A PASS produced this way is **not of full value** — note there that making up for the subagent diagnosis is recommended.
- You start the fixing fixer subagents also as subagents of the platform, by the name of their installed definition (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`), with their own wrapper prompt — see "The self-healing loop".
- **The `*-input-from-prev.md` files (IP1) are inputs too:** the subagent reads the `spec-`/`plan-`/`tasks-input-from-prev.md` files in the folder of the cycle (whichever exists), and reports an open `[ ]` item **as a coverage gap**. The reason: an open item means that an earlier phase handed over a piece of information that the consuming phase neither built in nor dropped — this is just as much a gap as a requirement without a task.

  > **05 does NOT examine `validate-input-from-prev.md`:** its consumer is 07, which runs after the analyze — there it is rightfully still open.
  >
  > **The fix modes of the loop (the fixer subagents) still do not read and do not write these files** (IP1/6). This check is therefore a **diagnosis**: the finding names the deficiency of `spec.md`/`plan.md`/`tasks.md` (what was left out), it does not ask for the handover file to be ticked off. Ticking off is the business of the normal (non-fix-mode) phase run.

---

## Severity classification — three levels

Every finding gets one of the three levels. The labels are in English, in both languages:

- **<status:must_fix>** — mandatory: the loop fixes it **without asking**. Every blocking item of the mechanical gate (`G-NN`) belongs here, and the analysis item that meets one point of the closed list of criteria below and brings its evidence as well.
- **<status:suggested>** — a suggested fix that may block: the user decides about it.
- **<status:nice_to_have>** — a non-blocking refinement (the non-blocking suggestions of the gate belong here too, with a `G-NN` identifier): the user decides about it.

**`<status:must_fix>` is tied to a closed list of criteria.** An analysis item is `<status:must_fix>` only if it names the criterion and brings the prescribed `file:line` specifics in the `<field:f_evidence>` field; otherwise — and in case of doubt — it is `<status:suggested>`. The test question: *without this would `06` implement something else or nothing, or would `07` be unable to prove that it is done?*

| Code | Criterion | The mandatory content of `<field:f_evidence>` |
|---|---|---|
| `MK1` | coverage gap — a `DoD-NN` / requirement does not reach a `[P-…]` or a task | the place of the `DoD-NN` + the missing link |
| `MK2` | contradicting specifics — two documents give different concrete values for the same thing | `file:line` of both sides + the two verbatim values |
| `MK3` | unexecutable task — a non-existent command / file / prerequisite without a creating task, or it cannot run because of the order | the task + the missing element + that it has no creator |
| `MK4` | unprovable done — for a `DoD-NN` there is no test running in `07`, or the acceptance criterion cannot be decided | the `DoD-NN` + the missing / undecidable element |
| `MK5` | violation of a mandatory rule — a conflict with a mandatory rule of `conventions.md` / `test-conventions.md` | the `file:line` of the rule verbatim + the violating place |
| `MK6` | dangerous operation without protection — a destructive step affecting a shared environment without approval / restore, a secret on the command line | the step + the missing protection |

**Not `<status:must_fix>`:** rewording; duplication that carries no different value; a missing detail that can be derived; style, tone, path format.

**The gate re-classifies.** The gate of the report (`--report-only`, RC6) flags a `<status:must_fix>` analysis item that lacks the `MK` code or the evidence (`MK2` / `MK5`: two `file:line`, for the rest at least one): you **re-classify it as `<status:suggested>`**, and the user decides about it. The own blocking items of the gate (`G-NN`) are `<status:must_fix>` even without a code — they are the results of a machine check.

**The category stays.** Every item bears its category (duplication · under-specification · ambiguity · coverage · convention conflict · executability; for the items of the gate "mechanical gate" + the rule of the gate); the `MK` code stands only on a `<status:must_fix>`, with the name of the criterion ("unexecutable task (`MK3`)"). The table has separate `Category` and `Severity` columns.

**The condition of PASS:** the closing iteration brought no new `<status:must_fix>`, and in every iteration every `<status:must_fix>` and every requested `<status:suggested>` / `<status:nice_to_have>` was done. An item not asked for does not block.

---

## Step 0 — the mechanical gate (`analyze-gate-check.py`) — before EVERY diagnosis

The checks that can be decided mechanically are **not done by the `as-analyzer` subagent**, but by a script — deterministically, cheaply, without false alarms:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration <N>
```

_(Run from the root of the project, the default values `--repo-root .` and `--conventions conventions.md` are fine. If `conventions.md` is somewhere else, give it: `--conventions <path>` — without it the `G1` gate-configuration check is skipped. `--iteration <N>` is the number of the iteration now starting: the gate also writes its items and the test identifiers that exist in the plan at that moment into the `analyze/iter-NN/gate-findings.md` gate record — the gate of the report checks from it that no gate item disappeared, and that the "how it would be correct" field does not refer to an identifier born during the fix. On the feedback runs after the fix (4.b) `--iteration` is **not** needed: the record belongs to the moment of the diagnosis. In a new run after a closed run (branch 2 of "Continuation") the call gets the `--since auto` flag as well: the gate still measures the whole cycle, only the slices narrow down to the change.)_

**What it covers:** plan-ID format/uniqueness (P1), the presence of a task→plan reference (P2), a reference to a non-existent ID (P3), an ID without a task, or a `Plan coverage` row pointing to a non-existent task (P4), an ordinal reference (P5), a marker on every task (T1), `[OPS]` on a repo file (T2), a status-updating task (T3), `⟂` symmetry (T4), an unfilled placeholder in a `[CHECK]`/`[OPS]` command (T5), a missing/duplicated `DoD-NN` (D1), an after-the-fact identifier of the form `DoD-NNb` (D2), the presence of the mandatory tables (S1/S2), the **scope gate** (`SC2`: every row of `<sec:reverse_coverage>` names a spec source — a `DoD-NN`, a `spec.md` place or a `<status:support_marker> — <reason>` marking; `SC3`: every `[P-…]` section of `<sec:planned_changes>` is listed in the table) — **and the mechanical layer of category 6 (AG3):** the existence of an artifact being run / a creating task (A1 = 6.a), resolving a plan `path:line` anchor (A2 = the file level of 6.g), the validity of an anchor line number (A2b, suggestion), the hard floor of the artifact voice (A3 = 6.h `🔴`/"Tilos", suggestion) — **furthermore:** the take-over of the elaborated artifacts of the spec (`V1`) and the volume of the test sections (`V2`, KX3), the match of the **test target environment** (`EV1`–`EV5`: is there a declared target environment, does every run category say where it runs, is the target host in the command, is there a reachability probe, and does a non-local category not point to localhost), the executability of the **test scenarios** of the plan (`TS1`–`TS6`: is there a `TS-NN` block, is it complete, is the call and the expected result concrete step by step, is it free of placeholders, is the `DoD-NN` coverage bidirectional, is the numbering without gaps), the **conversion** of the spec test cases into scenarios (`TS7`: every row of the `Spec coverage` table names a `TS-NN` or the justification), the **data sheet of the test artifact** (`TA1`: what the file checks, the running command, fixture/test data, test function → `TC-ID`/`TS-NN`, and the `What it checks` column of the test-case table — TD7), the **purpose** of the planned change (`WY1`: every `[P-…]` entry says what we want to achieve and why), the **`.http` form** of the REST scenarios (`TS8`: where there is `curl`, there is an ```http block too — and vice versa), as well as the **run phase** (`PH1`: the `<field:f_phase>` column of the machine table has valid values, and a category remains for 07), the **test identifiers** (`TI1`: `TC-NN` a strict, gap-free number sequence; `TI2`: the `— test [TC-01]` reference of a task points to an existing plan test; `TX1`: one running `[CHECK]` runs one test), the **test coverage** (`TT1`: every `TS-NN`, `TC-NN` and every run category gets an owner in the `<sec:test_coverage>` table of tasks.md), the **output collision** of the `[CHECK]`s (`T6`: two tasks write into the same log file with `>`) and the **gate stamp** (`GA1`, suggestion: the header of a closed plan holds the result of the gate run), the path format (`R1`, RP1), the `<field:f_version_step>` machine field (`VS1`: only `major`, or the line is left out) and the anchor format (`A2c`, suggestion), as well as the **moving together of the gate configuration** (`G1`, GC1: the cycle touches the report structure, but the `## <sec:cv_test_reporting>` table of `conventions.md` does not move → the TR3 gate of 07 would look in the old place).

**The blocks of the output:**
- **`## <status:must_fix>`** — line by line `G-NN [code] (<ui:mk_target_phase>: NN) message`. Each of them is a `<status:must_fix>`, with the target phase of the script — take them **verbatim** into the table of the iteration, with the `G-NN` identifier and a `mandatory` decision cell. Do not question and do not re-evaluate these: they are the results of a machine check.
- **`## <status:nice_to_have>`** — the non-blocking suggestions of the gate, with the same lines: they get into the table of the iteration with a `<status:nice_to_have>` severity, and the user decides about them.
- **`## <sec:coverage_matrix>`** — the generated content of the "<sec:an_plan_coverage>" section of the report: the `DoD`-keyed table and below it the "<sec:an_supporting>" sub-table (the `[P-…]` sections marked `<status:support_marker>` and not tied to a DoD, with their tasks). It is also the input of the `s2-coverage` analysis (AG4).
- **`## <sec:inventory>`** — **not a finding, but the INPUT of `as-analyzer-exec`.** It contains the text of the anchored lines, the state of the artifacts being run and the voice hits that need judgement. **Hand it over verbatim to the `as-analyzer-exec` subagent** — thanks to this it does not need to run `Grep`/`Glob` rounds in the repo (this was the main cost of category 6).
- **`## <ui:mk_slices>` (SH1)** — **not a finding, but the INPUT of the three semantic analyses.** `--emit-slices` writes the slices into the folder of the cycle (`analyze/slices/s1-dup-underspec.md`, `analyze/slices/s2-coverage.md`, `analyze/slices/s3-conventions.md`); each is a verbatim cut-out of the design documents, exactly for the categories of the given analysis. **Give the analysis the path, not the content.** The folder hides itself with a `.gitignore`, so the phase-closing commit does not stage it, and it does not disturb the working-tree check either.

**Exit code:**
- **`0`** → there is no blocking mechanical finding (`<status:nice_to_have>`, inventory and slice may be in the output); start the four analyses, each with the block belonging to it.
- **`1`** → there is a `<status:must_fix>`; start the four analyses the same way, and handle all the findings together in the iteration.
- **`2`** → a usage error (a missing cycle folder or document) → STOP, report it to the user.

**The gate runs in every iteration** (after the fix too) — this way a mechanical regression cannot slip through.

> **The `as-analyzer` no longer gets a separate task for these.** If it still returns such a finding, it is a duplicate: the output of the script is authoritative.

---

## FAIL — category → target phase mapping

A cheaper LLM has to be given a concrete target, not "back to the appropriate phase". The category of the item to fix determines the fixing target phase (= which fixer subagent you start):

| Category | Target phase (fixer) | Reason |
|---|---|---|
| Duplication | 03 (at the design level), 04 (at the task level) | to the source of the redundancy |
| Ambiguity | 03 (technical decision), 02 (behavioural — rare) | where the notion has to be clarified |
| Under-specification | 03 (undefined component), 02 (missing acceptance criterion) | to the level of the missing decision |
| Convention conflict | 03 (mild), 00 (severe — review of `conventions.md`; to the user: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->) | in line with the logic of SK4 |
| Convention conflict where the cycle **deliberately** changes a convention (GC1) | **03** — the plan should design the update of `conventions.md` (+ **04** for the task) | the decision already exists; this is execution, not a convention review, so it does not go back to `00` |
| Coverage gap | 04 (re-mapping requirement ↔ task) | the task list is the deficient one |
| Coverage gap — an open `*-input-from-prev.md` item (IP1) | the **consuming** phase (02 / 03 / 04 according to the file) | that is where building in the handed-over info was left out |
| An error of a plan reference (PID1): a missing / non-existent `[P-…]` / ordinal reference / no task for a `[P-…]` | **04** | the references of `tasks.md` went wrong |
| An executable plan section has no `[P-…]` identifier (PID1) | **03** | issuing the ID is the business of the plan |
| An unfilled placeholder in a `[CHECK]`/`[OPS]` command (`T5`) | **04** | `06` issues the command verbatim: it would have to guess |
| Scope overreach (SC1 — `SC2`/`SC3`): a plan capability has no spec source, or a planned section was left out of the `<sec:reverse_coverage>` table | **02** (if the capability is needed → a DoD point), **03** (if it is not needed → an exception + `<sec:out_of_scope>`; if it is a supporting section → `<status:support_marker> — <reason>`) | it cannot be developed without an acceptance criterion |
| <sec:config_lifecycle> (KF1) incomplete or missing | **03** | the propagation of the parameter is a planning question |
| the `Dev deploy` cell names a source injected at deploy time without a reference (`C7`), or the reference does not pass on the value (6.i) | **03** | the link between the deploy-time configuration and the deployment is a planning question |
| A spec test case was not mapped onto a plan test case (TP1) / a missing environment preparation (TP3) | **03** | `as-test-runner` reads only the plan |
| A missing mandatory table (`<sec:spec_coverage>`, `<sec:reverse_coverage>` → 03; `<sec:plan_coverage>` → 04) | the owner of the table | a left-out table = a skipped gate |
| A missing/duplicated `DoD-NN` identifier | **02** | the per-item counter of 07 builds on this |
| An elaborated spec artifact truncated / merged in the plan (KX3 — `V1`/`V2` or semantic) | **03** | `as-test-runner` does not read the spec: what is left out here does not run |
| A test scenario is missing or not executable (`TS1`–`TS6`) | **03** | `plan.md` is self-contained: `as-test-runner` and the manual test plan too work only from this |
| A spec test case is not converted into a `TS-NN` (`TS7`) or the data sheet of the test artifact is missing (`TA1`) | **03** | based on the plan the test cannot be written and run |
| The purpose of the planned change is missing (`WY1`) | **03** | without a purpose it cannot be decided when the change is done, and whether a different solution is good |
| A `TS-NN` / run category without an owner in tasks.md (`TT1`) | **04** | the coverage chain has so far left out the tests: no task belonged to the scenarios of the plan |
| Two `[CHECK]`s write into the same file (`T6`) | **04** | the second run overwrites the evidence of the first |
| A missing test reference or a merged run (`TI2`, `TX1`) | **04** | the tick is not a statement tied to an identifier: it does not come out which plan test case ran |
| A test identifier not of the `TC-NN` form, with gaps, or outside the test tables (`TI1`) | **03** | `tasks.md` and the log of 07 refer to it — renumbering silently breaks the chain |
| The test does not run on the target environment of the cycle (`EV1`–`EV5`) | **03** | a test running against a local target turns green even if the deployed component did not even start |
| Path format (RP1 — `R1`) | the owner of the document: **02 / 03 / 04** | an absolute/machine-specific path to a file inside the repo is meaningless on another machine and in CI |
| The gate configuration does not move with the structure (GC1 — `G1`) | **03** (+ **04** for the task) | the gate reading `conventions.md` (TR3, the static checks) would run with the old value → 07 fails |

**The earliest affected phase wins:** if several categories FAIL and point to different target phases, the loop jumps to the **earliest affected phase** (02 < 03 < 04), and from there re-derives the downstream phases — otherwise the later phases would build on a faulty base. (A severe convention conflict points to `00`: this requires a human decision at the level of `conventions.md` — in such a case the loop stops and asks, it does not fix automatically.)

---

## Live report (AR1) — the report is created right after the diagnosis

The most expensive side effect of the phase was that during the whole run of the loop the user **did not see what was wrong**: on the disk only the `analyze/slices/` input slices appeared, and `analyze-report.md` was born only at the **end** of the loop. An interrupted or protracted loop thus left nothing behind that could be read.

**The rule:** `analyze-report.md` is created **right after the first merged diagnosis** — even **before the first fixer is started** —, with an `IN_PROGRESS` status, and it is refreshed at every step of the loop. This is your business (orchestrator), and it does not violate the read-only invariant: the report is not a design document.

**Every iteration writes into its own subsection** (`### <sec:an_iteration> N` under `## <sec:loop_log>`): `#### <sec:an_checks_run>` (the seven checks, below them the eight rows of `##### <sec:an_exec_checks>`) · `#### <sec:an_findings>` (the table) · `#### <sec:an_details>` (the detailed block item by item) · `#### <sec:an_fix>`. At the top of the report there is no merged item list; **the subsection of a closed iteration is not rewritten**.

**When you write / refresh it:**

| Point | What you write into the report |
|---|---|
| After merging the diagnosis of the iteration | The subsection of the iteration: `Checks run` + `Executability checks`, the findings table (the `<status:must_fix>` rows with a `mandatory` cell, the rest empty until the decision), the detailed blocks. At the first iteration the whole file with an `IN_PROGRESS` status — even if the diagnosis found nothing. **Then run the gate of the report** (`--report-only`): the `<status:must_fix>` items to re-classify (RC6) you put into `<status:suggested>` before asking the user. |
| After the decision of the user | The last column of the table (`[x]` / `[ ]`), and the task list of the iteration (`analyze/iter-NN/analyze-task.md`). |
| Before starting a fixer (loop points 2–3) | The `<field:f_current_step>` line of the header: which fixer runs on which identifiers; on the task list the affected items are `being fixed`. This is the first step of "Starting a fixer subagent" — the fixer starts only after it. |
| At a question stop (loop point 4) | On the task list the item is `question (<PHASE>/Q<nn>)`, and `<field:f_current_step>` shows that the loop is waiting for the user. |
| After the fix | The `#### <sec:an_fix>` block of the iteration (target phase, fixing agent, regenerated phases, what came out, result), on the task list the items `[x]` + `done`. |
| At the closing of the loop | `IN_PROGRESS` → `PASS` or `FAIL`, `<field:f_current_step>` = `closed`, the `<field:f_iterations>` line filled in, "<sec:an_plan_coverage>" from the gate output of the closing iteration. |

**The text of the item — understandable for a lay reader as well.** The report is **read by a human** who does not know the cycle and does not open the documents; they too should understand what is wrong, what its consequence would be, and what would be right. Therefore: full sentences; every identifier at its first mention with its meaning ("the `TS-02` scenario (asset download without a token)"); no rule code stands in the text. The fields of the detailed block:

- **`<field:f_evidence>`** (for a `<status:must_fix>`) or **`<field:f_contradiction>`** (for the rest) — *what contradicts what.* Name **both sides**, each with its own `file:line` reference: what one document states, and what the other. For a one-sided gap (no task for a `DoD-NN`, no acceptance criterion for a component) one side is the **gap**: say what is missing, and which point of which document would expect it. For a `<status:must_fix>` this is the evidence prescribed by the criterion.
- **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — the concrete consequence from the point of view of `06` or `07`: what would go wrong in the implementation, or what the validation could not prove.
- **`<field:f_how_correct>`** — *the target state*, from the point of view **before** the fix: what the document has to say so that the quartet is consistent. Not an identifier born during the fix (the gate measures this, RC7).
- **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

> **`<field:f_how_correct>` is not your design decision.** If the target state can be **unambiguously derived** from the other three documents (one side is obviously the one that lagged behind), write it down as a statement — this is what the fixer will carry out. If, however, a **real decision** is needed for it (which side is right, which technological path, how large its test scope is), then the **question to decide** goes into the field, and you put the question to the user — you do not decide it, and neither does the fixer.

**Verbatim take-over.** The text of the item is written by the analysis; you take it over **verbatim**, and you do not condense it at the merging either. Of two identical findings you keep one, and write the identifier of the other into the `Identifier` cell of the kept row. The identifier of the item (`G-NN` / `AF-NN` / `AC-NN` / `AN-NN` / `AX-NN`) comes from the gate or from the analysis — the same one you hand over to the fixer, and on which the rule of "an error that comes back even after two fixes" counts.

> **The text of the diagnosis is fixed at the moment of the diagnosis.** The result of the fix goes into the `#### <sec:an_fix>` block of the iteration and onto the task list, you do not rewrite the fields of the item. An item returning from an earlier iteration appears in the new iteration **with the same identifier**, marked "recurring, from Iteration N".

---

## The decision of the user: what should we fix

The diagnosis is cheap, the fixing is expensive. A `<status:suggested>` or `<status:nice_to_have>` item would improve the document — but whether it is **worth** running a fixer, a downstream re-derivation and a re-analysis for it is **the decision of the user**, not of the phase. A `<status:must_fix>` is different: without it the implementation would build on a faulty base, so the loop fixes it **without asking**.

**The rule:** after every diagnosis — including the first one —, after refreshing the report and the gate of the report, the loop **stops**, and in a single question the user selects which **new** `<status:suggested>` / `<status:nice_to_have>` items they want fixed. The decision goes into the last column of the table (`[x]` / `[ ]`), and it does not change afterwards. The `mandatory` and `[x]` rows get onto the task list of the iteration; you start a fixer **exclusively** for these.

**Within an iteration the loop does not ask** (apart from the question stop and "your decision needed", see there): it works through the task list. What the next iteration finds as **new** comes before the user at the **next** decision.

### When the question is left out

- **There are only `<status:must_fix>` items** (no new `<status:suggested>` / `<status:nice_to_have>`) → **there is no question**: the `<status:must_fix>` items get onto the task list, and the fixing starts at once (if there is none of those either, the iteration is the closing iteration). The only exception: an item that comes back even after two fixes — its cell is "your decision needed", and you ask about that one (see below).
- **An item already decided in an earlier iteration** → you **never ask about it again.** If the analysis finds an item again that the user did not ask for earlier (`[ ]`), it stands in the table with the same identifier and a `[ ]` cell — you do not reopen the decision.
- **On a continuation** (an interrupted run): the task list of the iteration is the anchor — the items on it are already approved, continue them without asking.

### How to ask

A single message, a numbered list — one line and one recommendation per item, nothing more:

```
[THE DECISION OF THE USER · Iteration <n>/<max X>]
The analysis found <n> new suggested items (the <k> Must fix items I fix without asking). Which of them should we fix?

1. AF-02 · Suggested · 03-plan · <one sentence: what contradicts what>
   Recommendation: FIX IT — <half a sentence: what would go wrong in the implementation>
2. AN-05 · Nice to have · 03-plan · <one sentence>
   Recommendation: CAN STAY — <half a sentence: why it does not divert the implementation>
...

Answer: `all` · the numbers/identifiers of the ones to fix (e.g. `1,3`) · `none`
(The items not asked for stay in the table of the report with a `[ ]` cell, and I do not ask you about them again.)
```

At the end of your answer give the direct, clickable link to `analyze-report.md` — the detailed justification can be read there, it does not need to be repeated in the question. This is the **only** point where you ask for several decisions in one message: the nature of the decision is the list, not asking one by one.

**The recommendation is your judgement, and it answers a single question: would this item divert the implementation?**
- **FIX IT** — without it the developer (or the `06` agent) would probably implement the wrong thing, or `07` would hardly prove the done state, but the item did not reach the criteria of `<status:must_fix>` (or the gate re-classified it).
- **CAN STAY** — the item would improve the document, not the implementation: rewording, merging duplicates, artifact voice (6.h), path format (`R1`), an ambiguity whose practical reading is unambiguous.

You give a recommendation, not a decision: if the user does not ask for a `FIX IT` either, acknowledge it **without argument** and record it.

### Processing the answer

- **The requested items** get `[x]` in the table, and together with the `mandatory` rows they get onto the task list of the iteration (`analyze/iter-NN/analyze-task.md`). You always determine the **earliest target phase** from the **open** items of the task list.
- **The items not asked for** get `[ ]`, and stay in the report (audit trail). The later iterations do not ask about them again.
- **`none`, and there is no `<status:must_fix>`** → no fixing starts: this iteration is the closing iteration, the report closes with a `PASS`, the `[analyze-loop]` marker is not even put on, but the phase-closing commit is **mandatory all the same**. Say in one sentence that the implementation starts alongside known, consciously accepted suggestions, and that the items can be taken back from the report any time.

### An error that comes back even after two fixes — "your decision needed"

If the fixer tried to fix an item **in two consecutive iterations**, but the analysis **found it again both times**, at the third finding the cell of the table is **"your decision needed"** (for a `<status:must_fix>` too), and the text of the row says "came back even after two fixes". After two unsuccessful fixes the most likely explanation is not that the fixer is clumsy, but that the item **requires a real decision** (technological base, configuration path, test scope) which the fixer by definition cannot make. In such a case:

1. the **question to decide** goes into the `<field:f_how_correct>` field;
2. the loop **stops**, and you ask the user with the phase-header format;
3. if the answer asks for a fix, the item gets onto the task list with the answer, and the fixing starts with it; if not, the item does not get on.

The gate of the report (RC10) measures it mechanically: if an identifier was on the task lists of two consecutive iterations, and it appears in the third table too, its cell can only be "your decision needed".

### The task list of the iteration: `analyze/iter-NN/analyze-task.md`

- **Its place:** `specs/cycle-NN-<cycle-name>/analyze/iter-NN/analyze-task.md` (AD1), with the numbering of `### <sec:an_iteration> N` of the report. **For its structure see the "analyze-task.md structure" section.**
- **Its content:** exactly the `mandatory` and `[x]` rows of the iteration — no more, no less (the gate of the report measures it, RC1); a "your decision needed" row when the answer of the user asks for a fix.
- **The `<field:f_what_to_do>` field takes over the `<field:f_how_correct>` field of the report, verbatim** — it cannot be more concrete than that. What is not in the report (an address, a URL scheme, a path, a column name, a command), you do not add here either: the fixer writes the concrete form of the target state from the document and from the schema of the gate.
- **Its only writer is you** (orchestrator). The fixers **may read** it, but they do not write it — next to a parallel fix batch (LF1) two fixers would write the same file. You still hand over their input (the item list filtered for them), the ticking off is your business.
- **Its states:** `open` · `being fixed` · `question (<PHASE>/Q<nn>)` · `done` (`[x]`). The iteration closes when every item of it is done — only after that does the re-analysis start (RC3).
- **The list of a closed iteration is not rewritten.** What comes up again in a later iteration gets into the table and the task list of the new iteration, with the same identifier.

---

## The self-healing loop (orchestrator loop)

In case of FAIL you do **not** simply hand control back to the user. Instead, you orchestrate an iterative fixing loop until it is PASS, or until you reach the `max X` limit.

### One iteration of the loop

0. **Diagnosis.** The mechanical gate with `--emit-slices --iteration <N>` (step 0), next to it the `analyze_scan` anchor with the iteration's folder (see *Plugin anchors*; its fixable items are items of the task list), then the four analyses in a single message (see "The four analyses"). You merge the result, and write the subsection of the iteration (see "Live report (AR1)"). If the report does not exist yet, **create it now** with an `IN_PROGRESS` status — BEFORE the first fixer is started. Do not start a fixer without a report: the user would have nothing to read about what the loop is working on.
0.a **The gate of the report + the decision of the user.** Run: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. Put a `<status:must_fix>` item to re-classify (RC6) into `<status:suggested>`, fix the other flagged errors in the report, and run it again until it is clean. The `[RC11]` warning of the gate (a `<status:must_fix>` that looks like an assumption, without evidence in the repo) is not an error: the item stays `<status:must_fix>`, but you show it to the user together with the warning at the decision. You fix an error according to the output of the gate — the output names the faulty place and the missing element —, you do not read the source of the scripts of the framework: reverse-engineering is more expensive and less precise than one more run. After that ask the user about the new `<status:suggested>` / `<status:nice_to_have>` items (see "The decision of the user"), write the decision into the table, and write the task list of the iteration. **If the task list is empty** (there is no `<status:must_fix>`, and the user asked for nothing) → this is the closing iteration: jump to "Status handling → PASS".
1. **Determining the target phase.** From the categories of the **open** items of the task list of the iteration (according to the mapping above), determine the **earliest affected target phase** (02/03/04). This is the entry point of the fixer. Every further point of the loop works **exclusively with the open items of the task list**.
1.a **Local fix batch — PARALLEL start (LF1).** Before you step onto the sequential path, classify the open items of the task list:
   - a **local** item = its fix can be done within its own document, and **by definition it has no downstream effect**: refining a wording, resolving an ambiguity with a metric, merging duplicates, artifact voice (6.h), path format (`R1`), a typo, adding a missing or repairing a broken `[P-…]` reference (`P2`/`P3`/`P5`);
   - a **structural** item = everything else: a coverage gap, a missing task or plan section, a missing acceptance criterion, a convention conflict, a KX3 truncation, an executability error.

   **If there are EXCLUSIVELY local items on the list:** start the affected fixers **in a single message, in parallel** — one per document, each with the list filtered for it. The downstream re-derivation of point 5 is then **skipped** (every fixer gives `downstream-effect: none`). If a fixer still reports `yes`, handle it the usual way, and write into the `#### <sec:an_fix>` block of the iteration which item you mis-classified.
   **If there is even one structural item on the list:** from point 2 on, the usual sequential path follows (earliest target phase → downstream). The **local items** of the affected document then **ride along** on the same fixer call — they do not deserve a separate fixer call.

   > **NEVER start two fixers on one document in parallel** — they would write the same file. The parallelism is between documents, not between items.
   >
   > **Why it wins.** The frequent case is many small findings. Sequentially this is `02 → 03 → 04`: three fixer calls, plus the downstream re-derivation between them. This way it is a single parallel batch, whose elapsed time is that of the slowest fixer.
2. **Putting on the status marker.** From the target phase downwards switch the status of every affected document to the non-done state matching the phase, with an `[analyze-loop]` marker (e.g. `<status:draft> [analyze-loop]`). The marker indicates: fix mode is active → the fixers step the status automatically (see the `[analyze-loop]` marker rule), and after an interruption it indicates that the document was reopened by the loop.
3. **Starting the fixer subagent** with the wrapper belonging to the target phase (see "Starting a fixer subagent").
3.a **Write boundary — after every fixer return (WB1).** A fixer may write only inside the cycle folder (the fix mode of `02` also its own `TMP-NN` row in the roadmap). After every fixer call — after each one in the parallel batch, on the restart after a question stop and for the downstream fixers too —, **before 4.a** run:

   ```bash
   python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> --phase 05-analyze
   ```

   - **`exit 0`** → on to point 4.
   - **`exit 1`** → **STOP.** Something changed outside the cycle folder — the fixer wrote it, or the user's own work sits in the working tree. You restore nothing on your own: ask about the listed files one by one, in the phase-headed format, with this question:

     <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

     The user's own change stays: pass it with `--keep <file>` in the following runs, and note it in the `#### <sec:an_fix>` block of the iteration. The fixer's change is brought back to the state of the commit in the script's `Alap:` line (`git checkout <base> -- <file>`; if it did not exist there yet, delete it), and if the change belongs in the plan, restart the same fixer with the instruction to write it into its own document (this is not a new iteration). Then run the script again.
   - **`exit 2`** (usage error) → print the error and ask the user how to go on.
4. **Handling a question stop.** If the fixer reported open questions in its summary (new `Qnn` entries in `*-questions.md`): put them to the user **one by one**, with a phase header (see "Phase-headed question format"), carry the answer over into `*-questions.md` (`[x]` + the decision), then **restart the same fixer** with the question now answered. This does not count as a new iteration.
4.a **"Did anything change at all?" sentinel — N.** After the fixer returns, run: `git diff --stat -- specs/cycle-NN-<cycle-name>/`.
   - **If the diff is empty**, and the fixer did **not** add a new `Qnn` question either, then the documents are unchanged — the next diagnosis would **certainly give the same items**. In such a case **do not start a re-analysis**: stop, and ask the user how to continue (a manual fix / leaving the item out / a review of `conventions.md`) — with the phase-headed question format. Note it in the `#### <sec:an_fix>` block of the iteration: `the fixer made no change`.
   - **If the diff is not empty** (or there is a new question) → on to point 4.b.


4.b **Mechanical feedback after the fixer — G (after the self-check of the fixer, GS1).** Before returning, the fixer runs the gate itself, and reports the result in the `gate:` field. This point is therefore **a safety net, not a basic step:** if the `gate:` field is `clean`, run the gate once (step 0, with `--emit-slices`, because the slices have to be refreshed anyway, but **without `--iteration`**), and if there really is no mechanical `<status:must_fix>`, **go on to point 5 without a single further fixer call**. The send-back branch below lives only if the self-check of the fixer did not converge (`gate: remained — …`), or the gate still finds something.
   - **There is only a mechanical `<status:must_fix>`** (so exclusively the output of the gate) → **send the items of the gate back to the same fixer**, verbatim. This is **not a new iteration**, and it **does not start an analysis**: the loop counter does not grow.
   - **There is no mechanical `<status:must_fix>`** → on to point 5.
   - **Limit:** run this same feedback **at most twice** in one iteration. If the fixer returns a mechanically faulty document for the third time as well, go on from point 5, and note it in the `#### <sec:an_fix>` block of the iteration: `the mechanical regression of the fixer did not converge` — the diagnosis of the next iteration will find it anyway.


5. **Downstream re-derivation — CONDITIONALLY.** After fixing upwards, the phases below the target phase have to be aligned (`02 → 03 → 04`) — **but only if the fix has a downstream effect.**
   - The return summary of the fixer mandatorily contains a **`downstream-effect:`** field (see "Starting a fixer subagent"): `none`, or `yes — <what changed that affects the next phase>`.
   - **`none`** (typically: refining a wording, merging duplicates, fixing the artifact voice, a typo) → **do NOT start the downstream fixers.** A needless plan- or as-tasks-fixer run comes with a full document read, and may introduce a new error too.
   - **`yes`** → start the downstream fixer, and **hand it the text of `downstream-effect`** — this is the scope of the reconciliation. This is a **targeted reconciliation, not a full rewrite**: it preserves the closed `*-questions.md` decisions.
   - If the fixer did not give the field, **ask it back** in one sentence — do not guess, and do not run the whole chain on a "better safe than sorry" basis.
   - **The 4.b mechanical feedback runs after every downstream fixer too** — the reference order of `tasks.md` is typically broken precisely by the reconciliation.
6. **Closing the iteration and the re-analysis — a new iteration (SH1).** When every item of the task list is done (`[x]`), write the `#### <sec:an_fix>` block of the iteration (`Result: FAIL → <sec:an_iteration> N+1`), and open a **new iteration** from point 0 (the loop counter +1). The four analyses of the new diagnosis run **once**, in full mode within their own scope, and get two extra inputs:
   - **the table of the previous iteration** (the identifiers with the decisions) — the **first block** of the report of the analysis certifies item by item whether the fixed item got resolved (the identifiers of the previous iteration may be named in the text of the new one; they need no row in the new table), and for an item found again it uses **the same identifier**;
   - **the change of the design documents**: `git diff -- specs/cycle-NN-<cycle-name>/` (there is no commit during the loop, so the diff shows the whole change of the loop) — this is **navigation**: it should look at the changed sections first, because that is where the new gap is most likely. The scope of the examination, however, remains the **whole document**.

   > **A `PASS` can be given exclusively from a full diagnosis** — that is, all four analyses ran and gave an interpretable findings list (the seven rows of `Checks run` are `✓`); the `git diff` gives the focus, not the scope.

### The four analyses (E/SH1) — parallel start and merging

The diagnosis of every iteration is done by **four parallel analyses**, with mutually independent scopes. **Start them in a single message, so that they can run in parallel** — the elapsed time of the phase is thus that of the slowest analysis, not the sum of the four. The first three call **the same `as-analyzer` definition**, with a different scope; you give the name of the scope and the path of the slice in the starting message.

| Analysis (scope) | Definition | Categories | Its input | Prefix |
|---|---|---|---|---|
| `s1-dup-underspec` | `as-analyzer` | **1. duplication + 3. under-specification** (the KX3 truncation too) | `analyze/slices/s1-dup-underspec.md` | `AF-NN` |
| `s2-coverage` | `as-analyzer` | **2. ambiguity + 5. the content judgement of coverage** | `analyze/slices/s2-coverage.md` + the **generated coverage block** of the gate + the handover files + `cycle-design-input.md` | `AC-NN` |
| `s3-conventions` | `as-analyzer` | **4. convention conflict** | `analyze/slices/s3-conventions.md` | `AN-NN` |
| `as-analyzer-exec` | `as-analyzer-exec` | **category 6** (a test promised in the text of the plan, artifact ownership, destructive operation, anchor symbol, artifact voice) | `plan.md` + `tasks.md` + the **`## <sec:inventory>`** block of the gate | `AX-NN` |

_The input of all four analyses is extended with the **rebase file list** if BR1 brought in the main branch (see below)._

> **If the slices were not made** (the gate ran without `--emit-slices`, or the slice file is empty), that is not a stop: the semantic analyses work from the design documents, as they did before the slicing. This does **not** change the number and the scope of the analyses.

**The rebase file list (BR1/a) — only if BR1 brought in something.** In this case the **source tree** changed, not the design documents: the analysis sees nothing of this from its own `git diff` navigation. So hand over the file list to **all four** analyses, with this prompt:

> *"The files below arrived into the branch of the cycle by bringing in the main branch (rebase/merge), as the result of another cycle or a hotfix: `<file list>`. Check in a targeted way whether the references, anchors, signature and interface assumptions of `plan.md` and `tasks.md` pointing to them **still hold** (a renamed or moved symbol, a changed parameter list, a vanished export, a modified config key). The scope of the examination does NOT narrow because of this — this is focus, not scope."*

The file list is **focus, not narrowing** (the same principle as with the document diff): a `PASS` can still be given exclusively from a full diagnosis. A drift resulting from the brought-in changes goes on the usual path — finding → earliest target phase → fixer —, **there is no separate "rebase fixing" step**: the self-healing loop itself is the fix.

**The merging is your business:**
1. You write the items of the four analyses and the items of the gate into **one table** (`#### <sec:an_findings>`), each with its own identifier, category and severity. **Every identifier received gets in** — no item may disappear without a trace (the gate measures it, RC4).
2. **Duplicate filtering:** if several analyses gave a finding about the same `file:line`, keep the **more specific** one (typically the executability item of `as-analyzer-exec`), and write the identifier of the other into the `Identifier` cell of the kept row. **Do not rewrite** the identifier.
3. **An item not asked for earlier:** if the analysis finds an item again that the user did not ask for in an earlier iteration (`[ ]`), you take it in with the same identifier and a `[ ]` cell — you do not ask about the decision again.
4. **The `Checks run` table**'s seven rows (the six categories + the mechanical gate) say what ran, and how many findings it brought — the count matches the rows of the table with the same category (RC4). The eight rows of `##### <sec:an_exec_checks>`: from the report of `as-analyzer-exec` (the tests promised in the text of the plan, whose files the plan prescribes, the steps that modify a shared environment, the symbol judgement of the file and line references, the text addressed to the agent) and from the output of the gate (the scripts and files run, the status-updating task, the marking of the tasks, the file level of the anchors). On an error the cell points to the identifier of the finding ("Error — see `AX-01`."). Neither table holds a free-text block or a rule code.
5. **If one of the analyses runs into an error or does not give an interpretable list**, its `Checks run` row holds `✗`, and restart that one (this is not a new iteration). The categories of the missing analysis **do not drop out** — with a category without a diagnosis no PASS can be given.

### Starting a fixer subagent

- **First step — BEFORE starting the fixer: the header of the report and the task list.** Write into the `<field:f_current_step>` line of the header of the report which fixer runs on which identifiers, and set the affected items on the task list of the iteration to `being fixed` (together with the counter in the header of the list). Start the fixer only after that. If the run of the fixer is interrupted, or the user stops it, these two traces show what it was working on — without them a restarted run would see an already partly fixed item as open.
- The **system prompt** of the fixer subagent is the installed definition of the fixer wrapper of the target phase (call it by its name, not as a file): `as-spec-fixer` (02), `as-plan-fixer` (03), `as-tasks-fixer` (04). The wrapper **contains** the Fix-mode section of the phase and the quality gate of the phase (from a common source, inlined at build time) — there is no duplicated fixing logic, and the own gates of the phase apply automatically.
- **The fixer does not read a phase skill.** Every rule is in the wrapper; if a fixer still announces reading the skill, that is an error (it tempts a rerun of the whole phase instead of a targeted fix).
- **The input** to the subagent — **verbatim, without additions of your own:** the **open** items of the task list of the iteration (`analyze/iter-NN/analyze-task.md`) filtered for the target phase **together with the identifiers** (identifier + category + severity + the detailed block of the report: the problem with `file:line`, the `<field:f_why_blocks>` and the `<field:f_how_correct>` field) + the documents of the target phase. You copy the text of the items and of the detailed block; you do not add a "how to fix it" instruction or a concrete detail of your own (an address, a URL scheme, a path, a column name, a command). **Why:** a concrete detail invented by the caller may contradict what the document records elsewhere, and the fixer then starts resolving the contradiction instead of fixing. The message says in one sentence that the `file:line` references reflect the state of the diagnosis, and may go stale during the editing. `<field:f_how_correct>` is the **target state** of the fix — if it contains a question, the user answers first, and the answer goes to the fixer. **Do not drop and do not rewrite** the identifiers — the rule of "an error that comes back even after two fixes" builds on a verbatim identifier match.
- **The output** from the subagent: (a) a summary of the (mechanical) fixes done, (b) the **`downstream-effect:`** field (`none` / `yes — <what affects the next phase>`), (c) the identifiers of the **<status:op_new>** questions added to `*-questions.md` — those of the points for which a real decision is needed —, and (d) the **`gate:`** field (GS1): the result of its own closing gate run, (e) the **`replace:`** field (FD7): the `old => new` pairs of the replaced concrete values with the number of hits after the fix, or `none`. The subagent **does not ask the user directly** (it has no interactive channel); it only collects and returns. Asking is your business.
- **Completeness check on return.** Compare the handed-over list with the summary of the fixer: **every** handed-over identifier has to appear either as fixed, or as a `Qnn` question, or with an explicit "I could not handle it" justification. **If an identifier is silently missing**, do not start a re-analysis for it: ask the fixer back in one sentence what became of it. A silently skipped item would otherwise look as if the fixer had tried and failed — and the "after two fixes" rule would give a false picture. You turn an "I could not handle it" item into a question (with the phase-headed format), because the iteration closes only if every item of the task list is done. The **report of being stuck** of the fixer belongs here too (emergency brake: repeated edit failures, opening the files of the framework, an own item that does not get through the gate, the tool-call limit): the listed partial edits stay in the document, the item becomes a question. If the fixer reports that a concrete detail of the handed-over description differed from the document, and it wrote according to the document, you note the difference in the `#### <sec:an_fix>` block of the iteration.
- **A check search for the `replace:` pairs (FD7) — before closing the item.** For every `<old> => <new>` pair of the fixer's summary, run a search for the old value in the three planning documents: `git grep -nF -- '<old>' specs/cycle-NN-<cycle-name>/spec.md specs/cycle-NN-<cycle-name>/plan.md specs/cycle-NN-<cycle-name>/tasks.md`. If there is a hit that the fixer did not justify as left deliberately, the item **does not close**: you pass the hits into the input of the next fixer call, with the identifier of the item. You do not take over the fixer's hit count without checking.

### `max X` iteration limit + stopping

- **Default value: `max X = 3`.**
- **The unit of `X`: the iteration** — one diagnosis + the decision of the user + the fix. Every re-analysis opens a new iteration. The fixer restarts due to follow-up questions and the individual downstream fixer calls do **not** increase `X`.
- **Two mutually independent exit conditions:**
  1. **An open question** → the loop stops, asks; the user answers; the loop **continues** (this is not an error, and it does not consume an iteration).
  2. **`max X` reached without convergence** → the loop gives up (see "Status handling → FAIL").
- **The limit can be a `PASS` with a clean closing check.** If at reaching `max X` **there is no open `<status:must_fix>`**, and only a `<status:suggested>` fix requested by the user remained without re-analysis, before giving up you run a closing check: the mechanical gate on the whole cycle, and the analyses narrowed to the fixes of the loop (`analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --since HEAD` — there is no intermediate commit during the loop, so the lines changed since `HEAD` are exactly the fixes). Clean → `PASS`, the last iteration of the report marked as "closing check"; a new `<status:must_fix>` → it stays `FAIL`. The closing check opens no new iteration, and fixes nothing.

### The `[analyze-loop]` status marker

- **Format:** an `[analyze-loop]` suffix at the end of the status value, e.g. `<status:draft> [analyze-loop]`, `<status:open_questions> [analyze-loop]`.
- **Its meaning:** the document was reopened by the analyze loop, fix mode is active. While the marker is present, the fixers step the status **automatically** (without confirmation) — unlike the normal "confirmation before the status change" rule of 02/03/04. The user steps in only at the **decision**, at the **questions** and at the **final PASS**.
- **Taking it off:** at PASS (→ normal flow, the fixer gives the real closing status of the phase) or at giving up at `max X` according to the end state (see FAIL). The presence of the marker is at the same time the anchor of the continuation after an interruption.

### Commit strategy in the loop

- **In `analyze-loop` there is no per-iteration commit** — the history stays noise-free.
- **A single commit at the closing of the loop** (PASS or giving up at `max X`): `cycle-NN: 05-analyze`. This commit is **mandatory, on both branches** — for the procedure (stage → commit → deterministic check → feedback) see the *Phase-closing commit* section (PC1).
- **Interruption-safe:** the absence of the intermediate commit is made up for by the `[analyze-loop]` status marker + `*-questions.md` + the task lists of the iterations + <sec:loop_log> — the continuation can be reconstructed from these (see "Continuing after an interrupted run").

---

## Phase-headed question format

When you put a question to the user during the loop, always indicate **where** the loop stands. The template of the question:

```
[<PHASE> · Iteration <n>/<max X> · <PHASE>/<Qnn>]
<the text of the question>
```

- **Phase:** `SPEC` / `PLAN` / `TASKS` (the target phase the question comes from).
- **`Iteration n/max X`:** which iteration the loop is at.
- **`PHASE/Qnn`:** the identifier of the question with a phase prefix in the dialogue (`SPEC/Q07`, `PLAN/Q03`, `TASKS/Q02`). In the **files** the question stays a plain `Qnn` — the place of the file (`spec-questions.md` / `plan-questions.md` / `tasks-questions.md`) encodes the phase.

Rules: **one question at a time**, wait for the answer, and at the end of your answer place a direct, clickable link to the affected `*-questions.md`.

Example:

> **[PLAN · Iteration 2/3 · PLAN/Q05]**
> On a timeout should `callAcmeVerify` retry, or return a 504 immediately? The spec does not say.
> [plan-questions.md](file:///.../specs/cycle-NN-name/plan-questions.md)

---

## analyze-report.md structure

Create / refresh the `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` file (relative path format in the content of the document, `file://` forbidden). **The time of creation is the point after the first diagnosis, not the end of the phase** — see the *Live report (AR1)* section:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## analyze-task.md structure

Create the `specs/cycle-NN-<cycle-name>/analyze/iter-NN/analyze-task.md` file (AD1) **after the decision of the iteration**, and refresh it at the steps of the loop. This is the work list of the fixers; the "why" is in the report, the **to-do** goes here:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-task-struktura -->
```

---

## Quality check — before closing the report

The bigger part of the check before the closing is done mechanically by the gate of the report (`analyze-gate-check.py --report-only`, RC1–RC10) — running it on both closing branches of "Status handling" is mandatory. What it measures:

- **The `Checks run` table of every iteration** exists, with the seven rows (the six categories + the mechanical gate), and below it the eight rows of `Executability checks` (RC5) — this replaces the old question "did it return the executability inventory": an empty table does not prove that the analysis ran, seven filled rows do. Next to a `PASS` all seven rows of the closing iteration are `✓` (RC9).
- **The table is complete** (RC4): every identifier that appears in the iteration, every item of the gate record, and the counts of `Checks run` match the rows of the table; every analysis item has a detailed block.
- **The task list = the `mandatory` + `[x]` rows of the table** (RC1), and on the list of a closed iteration every item is done (RC3).
- **A `<status:must_fix>` only with a criterion code and evidence** (RC6); **the text floor** (RC7): the problem names at least one `file:line`, the fields hold no rule code, `<field:f_how_correct>` does not refer to a `TS-NN` / `TC-NN` identifier born after the diagnosis; **the fields of the detailed block** are there (RC2).
- **The five lines of the header are filled in** (RC8) — among them `<field:f_analyzed_state>`: the SHA of the main branch, the branch of the cycle and its tip, and whether the fresh main branch had to be brought in. `06` and the merge branch of the cycle end **compare it with the state at their own run**: if the main branch has moved ahead in the meantime, the `PASS` of `analyze-report.md` was made on an outdated base. (In a No-VCS project the value of the line is `—`.)
- **The rules of the decision** (RC10): the severity and the decision cell fit together, an item not asked for earlier did not get an `[x]` afterwards, and the cell of an error that comes back even after two fixes is "your decision needed".

What remains your judgement:

1. **Duplication** — reviewed spec/plan/tasks for redundancy?
2. **Ambiguity** — is every acceptance criterion measurable/decidable?
3. **Under-specification** — is every component and condition defined?
4. **Convention conflict** — does every design decision match `conventions.md`?
5. **Coverage** — did the generated coverage block of the gate get into the report ("<sec:an_plan_coverage>"), and is the content judgement of the `s2-coverage` analysis (`Affected DoD rows` + requirements beyond `DoD-NN`) carried over onto it?
6. **Executability and artifact ownership** — did the **mechanical gate** run in every iteration with `--emit-slices --iteration N`, and did you actually hand over the blocks of the gate to the analyses (AG3/AG4/SH1)?

If any category did not run, do not close the report.

> **A closed report is not a summary.** Experience shows that the very model which has an interest in a terse closing will not reliably hold itself to this list — the gate of the report makes it mechanical: the tables, detailed blocks and task lists of the iterations remain at the closing too.

---

## Status handling

### PASS (the loop converged, or clean at the first attempt)

The closing iteration brought nothing to fix: there is no `<status:must_fix>` in it, and the user asked for nothing from it.

Steps **in order**:
1. The report already exists (AR1) — **do not rewrite it from scratch**: set its status from `IN_PROGRESS` to `PASS`, the `<field:f_current_step>` line to `closed`, fill in the `<field:f_iterations>` line, write the subsection of the closing iteration (`Result: PASS`) and the "<sec:an_plan_coverage>" section from the gate output of the closing iteration. On the task list of every iteration every item is done.
1.a **The gate of the report — mechanical, not a self-check.** Run:
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   **If it gives a `<status:must_fix>`, do not continue with point 2** — add the missing rows, blocks, fields in the report, and run it again until it is clean. This is not a new iteration (it does not consume `X`): the report is your writing, not that of the fixers.
2. **Take off the `[analyze-loop]` marker** from every affected document — the fixers gave the real closing status of the phase (`<status:ready_for_plan>` / `<status:ready_for_tasks>` / `<status:ready_for_implement>`); check that this stands on each of them.
3. **First the `after_analyze` anchor** (see *Plugin anchors*; on `exit 2` no commit, a human decides). **One single closing commit** (there was no interim commit during the loop) — **mandatory**: done by the `phase-commit.py --phase 05` call of the closing message in point 5 below, per the *Phase-closing commit* section (the folder, `cycle-NN: 05-analyze`).
4. **If the user did not ask for some suggestions:** say in one sentence how many, and that they can be found in the tables of the report with a `[ ]` cell — the `PASS` was born alongside consciously accepted suggestions.
5. Tell the user the next step and the starting command of the phase:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Place the direct, clickable link to `analyze-report.md`** — in the phase's own sentence, **before** the output of `phase-commit.py`: the script's output is the end of the answer, nothing after it. Next to the link, also before the script's output, one line: if the user thinks the framework got stuck here (not the project's documents), `/as-report-alespec-issue` writes an analysis about it for the framework's developers — likewise if a fixer stopped with its emergency brake.

### FAIL (`max X` reached without a PASS)

The loop did not converge even after `max X = 3` iterations.

Steps **in order**:
1. The report already exists (AR1) — **do not rewrite it from scratch**: set its status from `IN_PROGRESS` to `FAIL`, the `<field:f_current_step>` line to `closed`, `<max X> / <max X>` into the `<field:f_iterations>` line, and the stuck state into the `#### <sec:an_fix>` block of the last iteration (which item remained, at which phase). On the task list of the last iteration the stuck items **stay open**: this is the work list of the continuation.
1.a **The gate of the report — mechanical, not a self-check.** Run the same command as on the PASS branch:
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   Next to a `FAIL` the open items of the last iteration deliberately stay open (RC3 looks only at a closed iteration) — but the completeness of the table, the detailed blocks and the text floor count here too: the `FAIL` report too has to remain a human-readable, fixable diagnosis for the continuation.
2. **Leave the `[analyze-loop]` marker** on the affected documents — this way the user (or a next session) sees that the loop reopened them, and where it got stuck.
3. **First the `after_analyze` anchor with `--stopped`** (see *Plugin anchors*; a `FAIL_*` only warns here). **One single closing commit** — **mandatory** (the FAIL branch is no exception), per the *Phase-closing commit* section; here without the closing tail, because the phase closes with a question, it does not send on to the next phase:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
4. A summary + a question to the user: summarize which item did not get resolved and why (e.g. a recurring ambiguity that the fixer cannot decide), and ask how to continue (a manual fix in the given phase / a decision on an open question / a review of `conventions.md` for a severe convention conflict).
   > **At the end of the answer place the direct, clickable link to `analyze-report.md`.**

<!-- INCLUDE:shared/phase-commit.md -->

In the block above the value of `<PHASE-TAG>` in this phase is: **`05-analyze`**. The commit happens **at the closing of the loop, once** — but **on every closing branch** (PASS and `max X` FAIL alike). There is no intermediate commit during the loop; the intermediate state is kept by the `[analyze-loop]` marker, the `*-questions.md` files, the task lists of the iterations and the Loop log.

> **Stopping rule (PC1):** if the status of `analyze-report.md` is `PASS` or `FAIL`, but the phase-closing commit is missing (a VCS project, `git log -1 --oneline` does not show the `cycle-NN: 05-analyze` commit; the `renumber` commit does not close the phase), **STOP** — commit first, and only then close the phase and give the next step.

---

## Questioning rules

- Ask only **one** question at a time, wait for the answer. **The only exception is the decision of the user** (what should we fix): there you ask for the decision on all the new `<status:suggested>` / `<status:nice_to_have>` items of the iteration in one message, as a numbered list — the list itself is the question.
- For questions during the loop use the **phase-headed question format** (`[PHASE · Iteration n/max X · PHASE/Qnn]`).
- Every time you ask a question or ask for approval, at the end of your answer you must place a direct, clickable markdown link to the affected file.
