# Quality gates, decision log and review

← [Back to the main page](../../README.md) · [Page index](README.md)

## 14. Sonar quality check

The validate phase (07) — if `conventions.md` contains a `## Sonar quality check` section — runs a Podman-based SonarQube analysis.

**The `Sonar mode` field decides** (in the Sonar section of `conventions.md`, mandatory, no default): `local` — a server running in podman on the developer's machine (without a token, or with an automatically generated token; instead of a token, the `--local` CI entry point checks that the server is reachable before the expensive step) · `central` — a central server, `SONAR_TOKEN` is mandatory, the project key is separate per cycle (`<project-key>-cycle-NN`, `{cycle}` in the scanner command) · `none` — the layer is skipped: `sonar-gate.py` writes `VERDICT: SKIPPED`, and this is **not** a green Quality Gate. The token comes from the project's `secrets/` folder or from the environment.

**The process:**
1. Starting the SonarQube server (if it is not running yet).
2. Running the scanner from the "Static and security checks" list of `conventions.md` (with the project's test-tooling script) — the items of the list are run verbatim by `static-checks.py`, and the Sonar analysis belongs there too.
3. The reports go into the folder of the **current validation round** (`test-report/validate/round-NN/sonar-report.md` + `.html`); a Quality Gate FAIL stops with a non-zero status.
4. **The evaluation of the Quality Gate is deterministic — it is done by `sonar-gate.py` from the Sonar Web API** (`/api/qualitygates/project_status` + `/api/issues/search`), not by reading the report with an LLM. The exit code decides:
   - **`0`** — QG OK (the `MINOR`/`INFO` hits do not block);
   - **`1`** — QG FAIL **because of a finding**: the printed `BLOCKER`/`CRITICAL`/`MAJOR` list in `file:line + message` form is the source of the fix tasks (the severity filtering has already happened);
   - **`3`** — QG FAIL **because of a threshold, without a blocking finding** (QG1): the script names the failed condition (e.g. `new_coverage: 71.2 (threshold: < 80)`). In that case **starting a fixer with an empty defect list is forbidden** — either a concrete coverage task is created, or STOP + human;
   - **`0` + `VERDICT: SKIPPED`** — `Sonar mode: none` stated that the layer does not run;
   - **`2`** — a usage error (a missing URL/projectKey/token, or a missing/unknown `Sonar mode`) → Sonar then runs through the `test-runner` subagent, the old way.

   With the `--out` switch the script also generates the `sonar-report.md` evidence into the round folder (TR3).

   > **⚠ The Quality Gate typically measures ONLY the new code.** The gate can be `OK` even next to a legacy `BLOCKER` (or one coming from a first analysis without a baseline) — verified on a live SonarQube. If the project wants to close this gap, with the `--fail-on BLOCKER` (or `BLOCKER,CRITICAL`) switch the script gives a FAIL even with a green gate. **Deliberately opt-in:** switched on in an old codebase, the loop would start producing fix tasks for legacy findings outside the scope of the cycle.
5. **PASS:** the validation continues. **FAIL:** the defects go into the round's report and the round's work list (`round-NN/validate-task.md`), the status of `tasks.md` becomes `Ready for validation [validate-loop]`, and the **07 self-healing loop** starts the `implement-fixer` subagent (06 fix mode) to fix the Sonar defects, and then re-validates with a fast round — up to three fix attempts (see section 16).

**Detecting modifications (SCM & Git Blame):** SonarQube uses the `.git` SCM and Git Blame data, and separates the **New Issues** from the legacy ones relative to the main branch (a git diff). The Quality Gate applies only to the newly modified lines.

---

## 15. The decision log (imp-decision.md)

`imp-decision.md` is the log of the hard decisions and dead ends of the implement phase (06) (`specs/cycle-NN-<cycle-name>/imp-decision.md`). If solving a task required at least 3 unsuccessful attempts:
```md
## T0XX — <short title>

**What the trouble was:** <a concise description of the defect>
**What we tried:** <the unsuccessful attempts in brief>
**What the solution turned out to be:** <the approach that finally worked>
```

---

## 16. The validation report (validation-report.md)

`test-report/validate/validation-report.md` tracks the runs of the validate phase (07), the results of the static checks and SonarQube, and the test failures — **in the PR round the same file is made in the `test-report/pr-validate/` folder**, and in quick-flow cycles it is written by `as-validate-quick-flow`. **The file is not written by hand by the orchestrator:** the `## Round N` chapters are opened (`open`), filled (`step`, `fix`) and closed (`close`) by `round-log.py` — including the creation of the `round-NN/` folder with the same number —, and the orchestrator adds only the free-text fields (the round's decision, the DoD justification). The counter of failures does **not live in the report**: `failure-counter.py` writes into the `failure-counter.json` machine file next to it, deterministically, not by the agent by hand.

**The report is made for human reading.** At its top one sentence explains the two round types: the **full round** runs every test, the static checks, the full code review, the Definition of done and, at the end, the review of the tests — PASS can only be given from such a round; the **fast round**, after a fix, runs only the fast tests, the failed item and the review of the fix. A round's chapter:

- **Steps (in execution order)** — one step per row, with the starting time; a skipped step appears with a reason ("skipped — fast round"); in the result cell first the conclusion, then the `test-runner`'s verbatim evidence (the issued command and `X passed / Y failed / Z skipped`);
- **Findings** — one table: `Identifier` · `Severity` · `What is wrong` · `What became of it`; the failed tests, the Sonar items, the review items (`MF-NN` / `SG-NN` / `NH-NN`), the items of the test review (`TMF-NN` / …) and the failed `DoD-NN` points all stand here, the review items with a link to the round's review. In the row of a `Must fix` the "What became of it" also says how many times it has failed;
- **Fix** — the fixer's input (the round's work list), what it changed, and what the two gates (write scope, contract integrity) said;
- the `DoD-NN` table and the round's decision.

The chapters are **appended**: an earlier round is never overwritten, and the `## Overall summary` collects which items ran more than once. An interrupted run is marked "interrupted", it does not vanish. There is no machine log at the end of the report.

**Stopping limit:** at most **three fix attempts**, on one shared counter — test, static, review and gate fixes all consume the same counter, because the steps are sequential: a test fix triggers a new review, and a review fix can break a test. `failure-counter.py` stops with `exit 3` on the **fourth failed round** (fast or full alike: both consume the three fixes), and with `exit 4` if an item comes back even after two fixes; in both cases the loop stops and a `failed-validation-NN.md` failure description is made, with the suggested phase (the mechanics of the loop are described in [section 4.5](self-healing-loops.md)). **One validation round = one entry** — logging a partial result is forbidden.

**The `test-report/` folder belongs to the reports too — broken down per round (TR5):** the artifacts declared in the `## Test reporting` table of `conventions.md` (Allure/Playwright HTML, coverage, JUnit XML) go here in every cycle, and are part of the cycle's git diff. Not into the root, but **into a separate subfolder per round**, so that evidence is kept of every round of a self-healing loop — the report belonging to a failure marked in the report's step table can thus be opened:

```
specs/cycle-NN-<name>/test-report/
├── implement/
│   └── check-log.md            # the log of the [CHECK] runs of 06 (command, attempt, counts)
├── validate/                   # the validation on the developer's machine
│   ├── validation-report.md    # the report — spans several rounds, appended
│   ├── failure-counter.json    # the counter of fix attempts (machine file)
│   ├── failed-validation-NN.md # at a stop: the failure description (numbered per folder)
│   ├── round-01/               # all artifacts of round 1: results.json, sonar-report.md/.html,
│   │                           #   code-review.md, test-review.md, validate-task.md, check-log.md
│   └── round-02/               # round 2's — never overwrites round 1's
├── pr-validate/                # the same in the PR round (run by CI); when skipped only skipped.md
└── dev-test/                   # the dev test (only with a deploy section): report, deploy log
```

The number in the folder name **must equal** the `## Round N` number of the report. The `report-gate-check.py` gate checks the folder of the given round with the `--report-subdir test-report/validate/round-NN` switch — **mandatory in a full round, not in a fast round** (a fast round deliberately does not run every test category, so the full report table cannot be satisfied either). Round folders are never deleted: those of failed rounds are the most valuable for tracing the failure.

---

## 17. The reviewer agent (agents/reviewer.md)

**When it is called:** by the **07 — Validation and code review** phase, in the **static layer** of the validation round (RV1) — next to the static checks and the Sonar Quality Gate. In a **full** round it looks at the whole diff; in a **fast** round at the diff of the fix, with the open items of the previous round. It starts only if the **fast tests** (unit/typecheck) are green; the heavy tests (E2E/regression) have **not run yet** at that point. With a failed fast test it does not start: the code cannot even be compiled. The reason for the order (VD13): fixing review findings changes the code, so it is cheaper to review first and spend the E2E stack only on a review-clean diff.

**What it does:** as a Task tool subagent it reviews the changes of the cycle branch (a git diff against the main branch) and produces a structured, **machine-parseable** report, **into the round's own folder**. The header gives the `Review state` field (the `reviewer` writes incrementally, so an interrupted review can be recognised), the round number and `What it looked at`; then comes a code-free summary and three sections, item by item in full sentences with a `file:line` place:
- **`Must fix`** — blockers; with an `**MF-NN**` identifier. `MF-NN` is a **stable identifier**: the orchestrator uses it to track how many times an item fails, so it must not be renumbered on a re-review.
- **`Suggested`** — a recommended, non-blocking fix, with an `SG-NN` identifier.
- **`Nice to have`** — a non-blocking refinement, with an `NH-NN` identifier.

An item has no tick and no "fixed" state: its **fate** (fixed, outside the cycle's scope, dropped) is stated by the "Findings" table of the round's report. The review of a fast round has a separate section showing the previous round's items.

**Output:** `specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md` (in the PR round `pr-validate/round-NN/code-review.md`) — **a separate file per round**, so an earlier round's review is not lost, and the PR review is not a separate place either, but the same skill. **It writes no log:** the history of the loop and the counter of fix attempts live in the report and in `failure-counter.json`.

**The criteria list lives in a shared block, and the fallback branch gets it too (RV-FB1).** The `## Review criteria` and the `Must fix` vs `Suggested` borderline are in one copy in `prompts/shared-en/review-checklist.md`, and the installer includes it into **two** places: the `reviewer`'s prompt **and** the reviewer-fallback block of `07`. By definition the fallback does not read the subagent's prompt — without this the review falls back there to the level of "look over the diff", which is exactly what happened in a live cycle. This list also got the **decidable question of an empty test body** (`TB1`): a new or modified test function without an assertion in the diff → `Must fix`.

The `reviewer` is a **read-only diagnostician** (like the `analyzer`): it writes only the report, does not fix, and does not ask questions. The fix is done by the `review-fixer` (= 06 fix mode) from the round's work list, and the conducting by the 07 orchestrator.

**The feedback loop:**
- **`Must fix`** → the **FAIL of the round** (not a separate loop): the item (`MF-NN`) goes onto the round's work list, the `review-fixer` fixes it **without a question**, and then a fast round + a mandatory full confirming round follow **with a re-review**. See the details in [section 4.5](self-healing-loops.md).
- **`Suggested` / `Nice to have`** → does not block; the orchestrator fixes it only if it stays within the scope of the cycle and is risk-free (the next round tests it anyway), otherwise it leaves it in the round's table.
- **No `Must fix` + green tests** → the review of the tests follows (in the full flow), then the validation is PASS, onwards to `08-doc-sync`.

---

## 18. The test-reviewer agent (agents/test-reviewer.md)

**When it is called:** the **07** phase, **at the end of the green full round** (and only in the full flow — the quick-flow validation has none). By then every test has run and is green, the review is clean, the DoD is satisfied, and the tests no longer change within the round; the question is not whether they are green but whether **they check what they should**.

**What it does:** a read-only diagnostician like the `reviewer` — it measures the cycle's test diff against three things: the recurring test expectations of `specs/test-conventions.md`, the spec's test cases and `DoD-NN` points, and the plan's `TS-NN` scenarios, according to the round's `results.json` (it does **not run** the tests). The two test points of the `reviewer` (do the tests cover the new logic, is there no empty test body) and `test-substance-check.py` stay where they are: the `test-reviewer` looks at what exists nowhere else. If there was a test change in the loop, it looks at that with emphasis.

**Output:** `test-report/validate/round-NN/test-review.md` (in the PR round `pr-validate/round-NN/test-review.md`), in the same three severities, with `TMF-NN` / `TSG-NN` / `TNH-NN` identifiers. A `Must fix` item turns the round into FAIL: a fix (by the loop's usual route), a fast round, a full round, then the review of the tests again. If a `TMF-NN` points to a requirement that is in neither the spec nor the plan, that is a case that cannot be fixed: the failure description points to `02` or `03b`.

---

## 19. The write-scope gate (write-scope-check.py)

The design phases and the fix round of the validation **may not write outside a defined place** — and a script measures this, not the agent's promise. `write-scope-check.py` works from the disk (git), so it says the same thing after a `/clear` or an interruption. It has two modes:

- **Design mode** (`--phase <phase-tag>`): the `02`, `03a`, `03b` and `04` phases, the fixers of `05` and the first two phases of quick-flow **may write nothing outside the cycle's folder** — even if the user explicitly asks: the request goes into the plan ("I wrote it into the plan, `06` carries it out"), the execution is the implementation's job. The script looks at the phase's own changes: the uncommitted working tree (with untracked files) and the cycle branch's own non-merge commits since the previous phase-closing commit, so main-branch commits brought in at a synchronisation do not count. A single exception: the cycle's **own row** in `specs/roadmap.md` (for `02` and quick-flow). It runs before the phase-closing commit; on a hit the phase stops and asks file by file, and **restores nothing** automatically.
- **Validation mode** (`--snapshot` before the fix, `--compare --round-dir` after): the fix round may freely write the cycle's code and tests and its own round folder; `spec.md`, `plan.md`, `tasks.md`, another round's or another cycle's folder, `conventions.md`, `specs/test-conventions.md`, `.ci/`, the pipeline files and `VERSION` are forbidden. On a violation the loop restores the fix and stops.

Exit code: `0` clean, `1` violation, `2` usage error (for example a project without version control, where the gate is skipped).

---
