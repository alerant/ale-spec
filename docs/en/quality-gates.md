# Quality gates, decision log and review

← [Back to the main page](../../README.md) · [Page index](README.md)

## 14. Sonar quality check

The validate phase (07) runs a SonarQube analysis. The `## Sonar quality check` section of `conventions.md` is **mandatory**: the interview of `00` fills it in (is there a central server, where the scanner settings live, exclusions, the coverage report, the Quality Gate), and afterwards no phase asks about it — Sonar runs automatically from the section. The gate of `00` reports an error if the section or the `Sonar mode` field is missing.

**The `Sonar mode` field decides** (in the Sonar section of `conventions.md`, mandatory, no default): `local` — a server running in podman on the developer's machine; **if there is no central server, this is the default**, and by default **without a token** (the scanner command gets no `-Dsonar.token`; with a token only at the user's explicit request; instead of a token, the `--local` CI entry point checks that the server is reachable before the expensive step) · `central` — a central server, `SONAR_TOKEN` is mandatory, the project key is separate per cycle (`<project-key>-cycle-NN`, `{cycle}` in the scanner command) · `none` — the layer is skipped, but **only on the user's explicit instruction**, recorded with a justification (`Sonar mode: none — <who, when>`; without a justification it is an error): `sonar-gate.py` writes `VERDICT: SKIPPED`, and this is **not** a green Quality Gate. The token comes from the project's `.alespec-secrets/` folder or from the environment.

**The process:**
1. **Starting the server automatically** (`local` mode): before the `sonar` row, `static-checks.py` checks the server (`api/system/status`); if it is not running, it starts it without asking, with the start command of `conventions.md` (a stopped container with `podman start`), waits for `UP`, and sets up access without a token on a fresh server. If the container runtime (podman / docker) is missing, or the start fails: `exit 4` (an environment failure), with a message naming the cause.
2. Running the scanner from the "Static and security checks" list of `conventions.md` (with the project's test-tooling script) — the items of the list are run verbatim by `static-checks.py`, and the Sonar analysis belongs there too. **Sonar runs only on this path:** no Sonar command goes into the machine test-run table (the cell lint flags it), and only `sonar-gate.py` produces the Sonar report — no project-specific Sonar report generator goes into the report table of `conventions.md`.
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

**The PR round without a central Sonar (`Sonar in CI`).** In CI there is no one to ask, so with centralized SDD, if there is no central server, `00` asks in advance whether the CI may start a Sonar container: the answer goes into `conventions.md` (`Sonar in CI: container` / `none`). If the field is missing, the PR round does not guess: it stops for a human decision (`exit 2`), and the failure description names the field. The conditions of the container on the runner: [Centralized CI](centralized-ci.md).

**The `Phase` column of the static table.** The fourth column of the `## Static and security checks` table says which phase runs the row: `implement`, `validate`, or both. `implement` may only be a fast check without a server (lint, type check, a fast secret scanner) — `06` runs these at the end of the phase (`static-checks.py --phase implement`) and fixes a failure itself; the `sonar` row and the heavy scanners are `validate` only (an `implement` value on the `sonar` row is an error). Every row of the old, three-column table is `validate` (with a warning).

**Further scanners, with a SARIF threshold.** After Sonar, `00` offers further security tools according to the project's stack (dependency vulnerabilities: `npm audit`, OWASP Dependency-Check, `trivy fs`; SAST: `semgrep`; secret scanner: `gitleaks`; container image: `trivy image`), preferably run from a container. The form of the `Failure` column is then `sarif: <file> ≥ <severity>` (e.g. `sarif: {round}/semgrep.sarif ≥ high`): `static-checks.py` processes the SARIF, and a finding above the threshold is a failed item of the round — passed item by item (rule, `file:line`, severity) to the fixer agent, like Sonar's `BLOCKER`/`CRITICAL`/`MAJOR` list —, one below the threshold goes only into the report. For a tool without SARIF, the failure condition is a non-zero exit code.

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

Four sections, each with an italic explaining line under its title ("What this table shows: …"):

- **Test steps** — one step per row, with the starting time; a skipped step appears with a reason ("skipped — fast round"; the row of a skipped test category can be written only by `round-log.py --skip-category`, a row typed by hand is not an exemption); the result cell holds a word and a sentence — the conclusion, then the `test-runner`'s verbatim evidence (the issued command and `X passed / Y failed / Z skipped`) —, without listing the items;
- **Findings** — one table: `Identifier` · `Severity` · `What is wrong` · `State`; the failed tests, the Sonar items, the review items (`MF-NN` / `SG-NN` / `NH-NN`), the items of the test review (`TMF-NN` / …) and the failed `DoD-NN` points all stand here, the review items with a link to the round's review. The **`State`** is valid at the closing of the round, with four values: `new` (this round found it), `open` (carried over from an earlier round, still failing — only this one carries the "failure N in a row" counter), `closed` (fixed in an earlier round, this round confirmed it), `not fixing` (with a reason; a `Must fix` cannot get it). `new` and `open` are both **open** — `close` and the merge gate (RV1) treat both as open. The state is not rewritten after the fix; whether the fix worked is told by the `closed` row of the next round. Then the `DoD-NN` table and the notes;
- **Fixed items** — the fix that ran after the round, item by item: `Item` · `What changed` · `Files`. `round-log.py fix --item` writes the row from the fixing agent's report in a fixed form (`FIXED: <identifier> | <what changed> | <files>`), and checks the `Files` column against the `changed` set of the `--json` output of the write-scope gate: a file that did not change cannot be named, and every changed file (outside the cycle's `test-report/` folder) belongs to at least one item — or to an `other` row with a reason;
- **Round verdict** — `close` writes the first sentence (continue / stop / PASS); after a fix `fix` completes it with the names of the fixers and the verdict of the two gates after the fix (`--verdict 'write-scope=<CLEAN|OUTSIDE>;contract=<CLEAN|REVIEW|SUSPECT>'`). If the verdict is missing from the decision of a fixed round, `validate-gate-check.py` signals it. In a re-validation after incorporating a failure description (`round-log.py open --revalidation`) the header of the report and the first sentence of the verdict of the first round name the incorporated failure description.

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

**Marking a spec conflict:** if an item comes from following a `DoD-NN` / spec sentence literally, or the correct fix would clash with it, the reviewer writes the `[spec-conflict: DoD-NN]` marking at the end of the item. The orchestrator takes a marked `Must fix` as a content error: a drift comes (even after the three fix attempts are used up), not a code fix against the `DoD`, and next to a marked item the failure description cannot suggest `06` (`validate-gate-check.py` fails). The identifier stands only at the start of the item line; free text refers to closed items by the number of the round.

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

**Output:** `test-report/validate/round-NN/test-review.md` (in the PR round `pr-validate/round-NN/test-review.md`), in the same three severities, with `TMF-NN` / `TSG-NN` / `TNH-NN` identifiers. A `Must fix` item turns the round into FAIL: a fix (by the loop's usual route), a fast round, a full round, then the review of the tests again. **A gate guards the timing:** `validate-gate-check.py` fails (`exit 1`) if a `round-NN/test-review.md` stands in a quick round or in a round with a failed step — a review "brought forward" would judge a test set that is still changing. If a `TMF-NN` points to a requirement that is in neither the spec nor the plan, that is a content error: a drift (with the user's approval) — the validation does not send anyone back to specifying or designing. **It measures an error-branch test against the desired end result:** for an error of a cleanup, a lock, a rollback or a secondary operation the test has to assert that the primary result / error is kept; if the literal reading of the `DoD` turns a successful result into an error, the item is a `Must fix`, with the `[spec-conflict: DoD-NN]` marking.

---

## 19. The write-scope gate (write-scope-check.py)

The design phases and the fix round of the validation **may not write outside a defined place** — and a script measures this, not the agent's promise. `write-scope-check.py` works from the disk (git), so it says the same thing after a `/clear` or an interruption. It has two modes:

- **Design mode** (`--phase <phase-tag>`): the `02`, `03a`, `03b` and `04` phases, the fixers of `05` and the first two phases of quick-flow **may write nothing outside the cycle's folder** — even if the user explicitly asks: the request goes into the plan ("I wrote it into the plan, `06` carries it out"), the execution is the implementation's job. The script looks at the phase's own changes: the uncommitted working tree (with untracked files) and the cycle branch's own non-merge commits since the previous phase-closing commit, so main-branch commits brought in at a synchronisation do not count. Exceptions: the cycle's **own row** in `specs/roadmap.md` (for `02` and quick-flow), into the input sections (`Input from prev cycle`, `Input for future cycles`) only appending or closing an item (for any phase), and **closing an existing item in the `spec-input-for-upcoming.md` of another cycle** (`[ ]` → `[x] … → taken over: …`, the text unchanged — this is how `01` taking it over, `02` processing it and quick-flow close the source item); any other change in that file, and any other file in the folder of the other cycle, is a violation. It runs before the phase-closing commit; on a hit the phase stops and asks file by file, and **restores nothing** automatically.
- **Validation mode** (`--snapshot` before the fix, `--compare --round-dir` after): the fix round may freely write the cycle's code and tests and its own round folder; the cycle's `spec.md`, `plan.md`, `tasks.md` and `spec-plan.md`, and its drift files, may be written too (the mechanical fix and the incorporation of an approved drift — whether a change is mechanical is decided by the structural comparison of `contract-guard.py`, see section 20); another round's or another cycle's folder, `conventions.md`, `specs/test-conventions.md`, `.ci/`, the pipeline files and `VERSION` are forbidden. On a violation the loop restores the fix and stops. The `spec-input-for-upcoming.md` of the own cycle (a detailed item meant for the next cycle) may be appended to even with `--round-dir`, in that of another cycle only an item may be closed.

Exit code: `0` clean, `1` violation, `2` usage error (for example a project without version control, where the gate is skipped).

---

## 20. The gates of the plan and the guards of the drift

After the approved spec and plan, **no phase sends the user back** to the spec or design phase (the model: [The full flow](full-flow.md#46-a-change-to-the-approved-spec-and-plan-a-mechanical-fix-or-a-drift) 4.6). Four machine gates belong to this — each a script, not the agent's judgement.

**The lint of the machine test-run table (`run-tests.py --lint`, `PH2` in the gate of `05`).** It looks at every row of the table, without running anything and before the phase filter — so an explanatory text written into a cell is caught at the end of the design, not in `07`. The rules live in the shared `doc_parsers.py`: `G1`–`G7` (cell syntax: a command only, the pipe as `\|`, no explanatory text) and `S1`; the `G3`–`G5` heuristics are only suggestions. With `--require-env`, an unset `${VAR}` is an error too (the variable comes from the environment or from the project's `.alespec-secrets/` folder; if it is nowhere, the round does not even start, `exit 4`). The `PH2` rule of `analyze-gate-check.py` calls the same module, in the mechanical gate of `05` and **after every fixer return**; the certain rules are `Must fix`. `06` lints the same way before running the tests, and the validation at the start of every round.

**The border between a mechanical and a content change (`contract-guard.py`, structural comparison).** The fix round of the validation may write the spec and the plan, but only mechanically. The old (`git show <base>:…`) and the new state are split by the same parsers as the gates: the rows of the run table paired by `Category` + `Phase` (the content columns and the selector tokens of the command — `-k`, `--tests`, `--grep`, the test file path — must match); the `Expected result` column of the `TS-NN` blocks; the `DoD-NN` rows (ticking is legitimate; a row is keyed by its identifier, independently of the checkbox, so a mere change of form — `- **DoD-01:** …` → `- [ ] **DoD-01:** …` — is not a content change; a missing checkbox is caught by the gate of `02`, by `D1` of `analyze-gate-check.py`). **A silenced review item:** the script collects the `MF-NN` items of the round's review from the **item lines** (`- **MF-NN** …`) of the `Must fix` section and the "Items of the previous round" section — a mention of an identifier in free text (a summary, a justification) is not an item —, and these must stand in the "Findings" table of the round. Anything changing beyond that is a content change: the fix is restored, and the drift path follows — except for the identifiers that an `approved` / `applied` drift names item by item. Quick-flow has no drift: writing `spec-plan.md` is allowed there, but a silent narrowing of the validation categories is a weakening (`SUSPECT`).

**The drift state (`drift-check.py`).** With a pending drift (`awaiting approval` / `approved`), `06`, `07`, `08` and the cycle end do not start (`exit 1`); an `applied` drift is complete only if the change was built into its place in the document, with the `(drift-NN)` mark and a row of the `## Changes` log (otherwise `exit 3`, item by item). `--next` gives the next free number. The validation may open at most three drifts per cycle (`failure-counter.py --can-open-drift`) — this is a **separate counter**, it does not look at the number of fix attempts: a content gap goes into a drift even after the three attempts are used up, because the classification runs before the stop for exhaustion. **The guard of a spec conflict** (`validate-gate-check.py`): if an open `Must fix` item of the stopping round is marked `[spec-conflict: …]`, and the `Suggested phase` of the failure description is `06`, the gate fails — for a marked item the outcome can only be a drift or the user's decision.

**Rerunning `05` (`analyze-gate-check.py`).** `--rerun-check` — whether the spec, the plan or the tasks changed since the cycle's last `05` commit (`exit 0` no · `1` yes · `2` there is no such commit); `--archive-run` — the `analyze/` content of the previous run moves under `analyze/archive/run-NN/`; `--since <commit|auto>` — the semantic round looks again only at the changed slices. The number of runs is capped, and at the cap a closing check runs ([Self-healing loops](self-healing-loops.md)).


**The architecture in the plan (`analyze-gate-check.py`, `AT1` / `AT2`).** The closing gate of `03a` (`--plan-code-only`), the entry and the closing of `03b` and `05` measure it too: `plan.md` has a non-empty `### Architecture in the cycle` subsection; if `conventions.md` prescribes no architecture (no `## Architecture` section, or `none prescribed`), it contains the "The project prescribes no architecture" sentence said out loud; if the section lists a layer table, the `Layer:` field of every `[P-…]` entry is a layer name of the table (several with commas) or `—`. **The transition by the status of the plan:** with `Draft` / `Open questions` a gap is `Must fix`; for an already approved plan it is a warning, `exit 0` — a running cycle does not fail because the framework was updated. The call direction and the content of the subsection are not machine checks: the `analyzer` measures them against the `## Architecture` section.
---
