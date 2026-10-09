# The artifact files of a cycle

← [Back to the main page](../../README.md) · [Page index](README.md)

## 10. The artifact files of a cycle

Every cycle gets its own folder: `specs/cycle-NN-<cycle-name>/`

| File | Phase | Content |
|------|-------|----------|
| `spec.md` | 02 | Business behaviour, requirements, affected areas, mock strategy, Definition of Done. The DoD points are **checkbox list items** (`- [ ] **DoD-NN:** …` — the gate of `02` flags a row without a checkbox with `D1`), get a **stable `DoD-NN` identifier** (DI1) and — strongly recommended — an **`· _evidence:_`** field (DI2: a test name / `cmd:` / `manual:`), from which 07 evaluates with a **machine join** using `dod-check.py`, without an LLM judgement. The mandatory **`## Temporary structures`** section declares every compatibility version and feature flag the cycle introduces as a `TMP-NN` row (type · what · removal criterion · deadline, a date for a flag) — or states `no temporary structure`; every row also has a row in the `## Removal items` table of `specs/roadmap.md`, joined in both directions by the `TMP1`–`TMP5` gate (`--temp-only`). |
| `spec-questions.md` | 02 | The open questions relating to the specification. The spec is only `Ready for planning` if there is no `- [ ]` here. |
| `plan.md` | 03 | The technical execution plan, the affected components, the planned changes, the test/verification strategy. **Self-contained:** every test case and `DoD-NN` point of the spec is mapped onto a plan test case (TP1, the `Spec coverage` table), the recipes of `test-conventions.md` are physically copied in (TC1/a), the **environment preparation** (token acquisition, starting the stack, the build/deploy/rollback of an individual component, seeding) with verbatim commands (TP3), the mandatory **`## Environment coordinates`** section (KO1: component base URLs, ports, health endpoints, verbatim start/stop commands, example REST calls including the token acquisition, test and API users with their passwords, every parameter — without a placeholder or an empty cell, enforced by the `C6` gate), the **configuration lifecycle** for every run mode (KF1; if the `Dev deploy` cell names a source injected at deploy time, with a `[P-…]` reference or the file of the existing deployment template — `C7` —, for a secret with the name in the `Required secrets` field of the deploy section), the **`Affects deployment`** field in the `Deployment` subsection (`yes — <what changes>` / `no — <why a plain package swap is enough>`; the gate compares it with the `[P-…]` files matching the `Deploy files` patterns and the deploy-time rows of KF1 — `DA1`) and the **reverse coverage** (a spec source for every plan capability — SC1) — before the closing, the full *Closing gate* (TP2) is mandatory. The three tables read by machine — the **Reverse coverage**, the **Spec coverage** and the **`### Machine-readable run table (run-tests.py)`** (TP4) — are described, with their structure, role and gates, in section [10.2](#102-the-tables-of-planmd). Also mandatory is the **`### Test scenarios`** section (TS1): one `TS-NN` block per test case with a `DoD-NN` reference, with `What we test` / `Prerequisite` / a step table / `Cleanup` rows — every row of the step table carries a **verbatim runnable call** and a **concrete, checkable expected result**, and for REST steps the block also carries the call in `.http` form (TS8) (the hard floor of TS3 rules out phrasings of the "runs successfully" kind). This is the primary source of the `TG-NN` groups of `as-manual-test-plan`. The **design** of the scenarios is driven by the `TD0–TD6` recipe (`shared-hu/test-scenario-design.md`): a dimension inventory for the count (TD1), the observation quartet for the content (TD2 — a counted side effect, directly read state, a negative control), countability (TD3), proof of isolation (TD4), a calibration sample (TD5) and a self-check before the closing (TD6). Every `[P-…]` entry carries a **`Purpose and rationale`** line (WY1: what will be true after the change, what trouble it eliminates, which `DoD-NN` it follows from), every row of the `Spec coverage` table names a `TS-NN` (TS7 — the test cases of the spec have to be converted, not copied over as free text), and under every `#### <test file path>` heading stands the **test artifact data sheet** (TA1: `How to run` · `Fixtures and test data` · `Test cases`). The **`**Target environment:**`** field (EV1) and the **`Environment`** column of the run table (EV2) are mandatory: for a non-local category the target host stands **in the command** (EV3), the `Prerequisite` calls the same place with a reachability probe (EV4), and `localhost` is forbidden (EV5). **The architecture in the plan:** under `Goal and approach` there is **always** the `### Architecture in the cycle` subsection (per layer what the cycle gets, the main call chain, the consequence of the processing model — without a prescription the "The project prescribes no architecture; …" sentence said out loud, with the affected modules), and if `conventions.md` prescribes a layer table, every `[P-…]` entry carries a `Layer:` field (a layer name of the table, several layers with commas, `—` for a non-code entry). |
| `plan-questions.md` | 03 | The open questions of the design stage. The plan is only `Ready for tasks` if there is no `- [ ]` here. |
| `tasks.md` | 04 | A checkboxed task list (with `[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` markers — a marker is mandatory on every task) + the prerequisite documents. For a destructive `[OPS]` operation affecting a shared environment, the approver and the rollback task are mandatory. **The plan link (PID1):** every task references the plan's stable `[P-…]` section identifier (not a serial number), a single primary source, with a sub-scope marker in the case of several tasks; the group headers list the plan IDs covered, and at the end of the file the reverse `Plan coverage` table (plan section → tasks) **and the `Test coverage` table** (TT1: every `TS-NN` scenario and every run-table category → creating task + running task, or a justification) are mandatory. **Entry gate (EG1):** the first step of the phase is actually running `analyze-gate-check.py --plan-only` — the status field of the plan is self-declared, and on a failing gate there is no tasks list. The command of a `[CHECK]` is the one-file command of the plan's test data sheet, and two `[CHECK]`s must not write with `>` into the same log file (T6). **The test link (TI2/TX1):** every test-writing and test-running task refers to the plan's test case at the end of the line in the form `— test [TC-01]` / `— test [TS-03]`, and **every test to be run is a separate checkbox** — one `[CHECK]` runs exactly one identifier, with a test-filtering command. |
| `tasks-questions.md` | 04 | The open questions of the tasks stage (used mostly by the 05 fix mode). `tasks.md` is only `Ready for implementation` if there is no `- [ ]` here. |
| `cycle-design-input.md` | created by: 01 · **filled in by: the user** · consumed by: **02, 03** | The cycle design input (CD1): a free-form cycle specification written by the user in their own words (expectations, an outline, examples). 01 creates it as an empty template in the cycle folder and draws attention to it; **filling it in is optional**. If there is content in it, `as-write-spec` processes its **behavioural** part (next to the entry in `roadmap.md`, as a primary input), and `as-write-code-plan` reads it automatically and lifts its **technical/procedural** part — self-containedly — into `plan.md`. Neither phase rewrites the file. |
| `spec-input-from-prev.md` | written by: 01 · consumed by: **02** | The handover between phases (IP1): behavioural details that came up in 01 but do not fit into the roadmap. Only if there is information to hand over. |
| `plan-input-from-prev.md` | written by: 01, 02 · consumed by: **03** | Technical/implementation details taken out of the spec or surfaced during the research. |
| `tasks-input-from-prev.md` | written by: 02, 03 · consumed by: **04** | Preparatory steps and ordering constraints for the task breakdown. |
| `validate-input-from-prev.md` | written by: 03, 04 · consumed by: **07** | Run prerequisites and operational knowledge for the validation (e.g. "a VPN is needed before starting the stack"). |
| `spec-input-for-upcoming.md` | written by: any phase of the cycle (`06` and `07` too) · taken over by: `01` or quick-flow of the **next** cycle, for an already taken-up cycle its `02` | A detail-rich item meant for the **next cycle** (field list, error cases, example request / response). Appended to the end of the file, only if it is not in it yet; a one-line pointer into the roadmap. Only if it has an item. |
| `analyze/analyze-report.md` | 05 | The cross-phase consistency report (`PASS` / `FAIL`), one chapter **per iteration** in the loop log: which six checks ran (duplication, ambiguity, underspecification, convention conflict, coverage, executability — the three semantic `analyzer` analyses, the `analyzer-exec` and the mechanical gate), the findings table (identifier · severity · what is wrong · target phase · whether the user asked for the fix), the fix and the executability checks. Severity has three levels: `Must fix` (blocking; the fix starts without a question), `Suggested` and `Nice to have` (the user decides on these). The closing chapter shows the coverage of the approved plan (generated by the gate). An iteration = one diagnosis + the user's decision + the fix. **Every analysis file lives in the cycle's `analyze/` subfolder.** |
| `analyze/iter-NN/analyze-task.md` | 05 | The **work list of one iteration**: the `Must fix` items and those whose fix the user asked for. The fixer subagents work exclusively from its open items, and the loop asks no questions within an iteration. Its only writer is the orchestrator. Next to it, `iter-NN/gate-findings.md` is the log of the mechanical gate. |
| `analyze/slices/` | 05 | The output of the mechanical gate's `--emit-slices`: the input of the three semantic `analyzer` analyses, as verbatim cut-outs of the design documents. It hides itself with a `.gitignore` and is not committed — a working file the user need not read. |
| `imp-decision.md` | 06 | The implementation decision log: non-obvious solutions and the stops after the 3-attempt rule. |
| `test-report/implement/` | 06 | **An official phase folder (TR6).** It always contains `check-log.md`; if the `**Report phases:**` field of `conventions.md` lists `implement`, then also the full report set of the closing state of 06 (the same table, the same `report-gate-check.py` gate, with `--report-subdir test-report/implement`). If not, the evidence is given by the first FULL round of 07. |
| `test-report/implement/check-log.md` | 06 | The append-only log of the `[CHECK]` runs: time, task, which attempt, mode (normal / validate-loop), the **command actually issued** and the counts (`X passed / Y failed / Z skipped`) — including the failed attempts. Without it, all that would remain from the implementation phase is the `- [x]` tick, which asserts the green but does not prove it (after a `/clear` the chat is gone). |
| `test-report/validate/failure-counter.json` | 07 · `as-validate-quick-flow` | The machine file of the failure counter, written by `failure-counter.py` (never edited by hand): at most **three fix attempts** on one shared counter, and the flag for an item that comes back after two fixes. A resumed run continues counting from it. |
| `test-report/validate/round-NN/code-review.md` | 07 | The code review report of the `reviewer` agent **per round**, in the round's folder (see above): a header (the state of the review, the round, what it looked at), a summary without codes, and three sections — `Must fix` (`MF-NN`, blocking), `Suggested` (`SG-NN`) and `Nice to have` (`NH-NN`) — with the items carrying no tick and no state: the fate of an item is shown by the `State` column of the findings table of the report. If the item comes from following a `DoD-NN` / spec sentence literally, or the correct fix would clash with it, the `[spec-conflict: DoD-NN]` marking stands at the end of the item — this becomes a drift, not a code fix against the `DoD`. The identifier stands as an identifier only at the start of the item line (`- **MF-NN** — …`); free text refers to closed items by the number of the round, without an identifier range — the machine reads the item lines. |
| `test-report/pr-validate/` | 09b · the PR round | The validation of the PR round: **the same set as `validate/`** (report, counter, `round-NN/` per round, `failed-validation-NN.md` on a halt), with its own numbering — the same skill runs (`as-validate`, in a quick-flow cycle `as-validate-quick-flow`), only into another folder. If the green local full round is for this same code, the round may be skipped: then only `skipped.md` stands here (which local round, which commit, the SHA of the main branch), and the merge gate reads the table of the last `validate/` round. |
| `test-report/dev-test/` | `as-merge-deploy-test` | The dev test of the PR-less cycle end, after the deploy (the deploy parameters: [conventions.md](conventions.md#deploy-to-the-test-environment-the-installation-in-one-place)): `results.json`, the test reports, `deploy.log` and `deploy-log.md` (what was deployed, where, with which tag, the health-check result). Produced only with a filled `## Deploy to the test environment` section. On a failure the evidence stays here, next to `diagnostics.log` (the output of `Failure diagnostics`, before the rollback), `rollback.log` (the output of the rollback command) and a `failed-validation-NN.md`. After a green dev test the skill writes the trace of the last successful deploy into the project's `.alespec-env/deploy.env` file (`DEPLOY_LAST_SUCCESS=<date> <version>`), and commits it with the evidence; the file lives outside the cycle folder, and while the line is missing, the next deploy is the first run of the chain. |
| `test-report/<folder>/failed-validation-NN.md` | written by: the validating skill · `as-merge-deploy-test` | A failure description when the validation or the dev test **waits for a human** (the three fix attempts ran out, or the failure cannot be fixed inside the loop): what failed, why the loop stopped, what it tried, which phase the fault may be in (`Suggested phase`: `06` for a code failure — a code-level decision —, `08` for a deviation of the generated documentation, the drift proposal `drift-NN` for a decision at the level of the spec / `DoD` and in the PR round — next to an open item marked `[spec-conflict]` it cannot be `06`, `validate-gate-check.py` guards it —, `tasks.md` in a quick-flow cycle; no phase for an environment failure and the drift limit — a human decides), and the copyable continuation command (at the drift limit, instead of a command, the open spec question, for a decision). The description does not address a design phase (`02`, `03a`, `03b`). An error of the approved spec and plan does not go here: it is a mechanical fix or a drift (see 10.3). Its status goes `Open` → `Incorporated` (written by the receiving phase) → `Closed` (after the next green run). Numbering runs **per folder** and is never reused. The receiving phase reopens its own document and works from it; the validation itself never changes the status of the design documents. |
| `test-report/validate/validation-report.md` | 07 · `as-validate-quick-flow` | The validation report on the developer's machine: one chapter per round (`## Round N`) with four sections — "Test steps" (one step = one row), "Findings" (with the `State` column: `new` · `open` · `closed` · `not fixing`), "Fixed items" (item by item what changed and in which file, checked against the files that changed) and "Round verdict" (after a fix with the fixers and the verdict of the two gates) —, each with an explaining line under it, and a summary at the end — written by `round-log.py`. In a re-validation after incorporating a failure description the `Re-validation` line of the header and the verdict of the first round name the incorporated failure description. The chapter opens by saying whether the round is a **full round** (every test, the full review, the DoD gate) or a **quick round** (the quick check after a fix: the fast tests, the failed item, the review of the fix); `PASS` can only come from a full round. Also the anchor for an interrupted run. In an old cycle the report sits at the root of `test-report/`. |
| `test-report/validate/round-NN/` | 07 · `as-validate-quick-flow` | A separate folder per round with **all** the round's artifacts: the test reports (per the `## Test reporting` table of `conventions.md`), `sonar-report.md`/`.html`, `results.json`, the output of the static checks, the round's **review** (`code-review.md`: `MF-NN` `Must fix` · `SG-NN` `Suggested` · `NH-NN` `Nice to have`; in a quick round also the state of the previous round's items), the review of the tests (`test-review.md`, with `TMF-NN` items — at the end of a green full round, full flow only; in a quick round or a round with a failed step `validate-gate-check.py` fails), the machine output of the write-scope gate after the fix (`scope-before.json`, `scope-after.json`) and, after a failed round, the **work list of the fix** (`validate-task.md`). The folder number = the `## Round N` number; earlier rounds' folders are never overwritten. |
| `test-report/validate/round-NN/sandbox-log.md` · `round-NN/sandbox/` | 07 · `as-validate-quick-flow` | The evidence of the **trial deploy** (only in the full round of a cycle that affects the deployment, in `sandbox` / `local cluster` mode): per subcommand (`down` · `up` · `smoke` · `diag` · `down`) the exit code and the tail of the output; `sandbox/result/` is the smoke result (preferably JUnit XML), on a failure `sandbox/diag/` holds the diagnostics (the log of the instance, the events of the target environment, the generated set, `deploy-snapshot.md`). The `sandbox` row in the `results.json` of the round (ran, failed, an environment error, or a stated skip with its reason). |
| `…/round-NN/results.json` | 06 · 07 · `as-merge-deploy-test` | The machine result of the round, written by `run-tests.py`: `started_at` (the start of the round — the TR7 freshness floor), `cycle` (`null` for an out-of-cycle run), `table_source`, **`commit`** (the `HEAD` SHA when the round started) and **`dirty`** (`true` if a **tracked** file had an uncommitted change — untracked files, e.g. the round's own reports, do not count), then the `results` and the `suggestions` per category. In a no-VCS project `commit` and `dirty` are `null`. No gate judges from the code state — it is an audit trail of which code the run was green on; the PR round's skip decision uses it. `--append` stops with `exit 2` on a differing `cycle`/`table_source`/`commit`/`dirty`. |
| `ale-spec.version` | written by `cycle-status.py --write` (before the phase-closing commits), and the closing step of `08`, of the quick-flow and of `as-validate-quick-flow` (`alespec-version.py --stamp`) | Which ale-spec version the cycle was made with: one line each, `<phase>: <the line of /as-version>`. The first closed phase writes the first line; a later phase appends a line only if the version (branch, commit, uncommitted source, platform) differs from the last line — so it shows if you reinstalled the framework during the cycle, or a phase ran on another platform. With `alespec-install.json` missing, the line is `unknown version`, and the phase does not stop. Part of the phase-closing commit. |
| `version-bump.json` | `as-merge-deploy-test` / 09b / CI `CE4/b` (no-VCS: the closing step) | The trace of the version bump, written by `version-bump.py`: `from` · `to` · `step` (`MAJOR`/`MINOR`/`PATCH`) · the reason · the starting branch · the `changed` files. `--restore` works from it (e.g. after a failed validation or dev test), and in a no-VCS project it guards against a double bump. The version itself lives in the **`VERSION`** file at the project root (one line of semver), not here. |
| `bugfix-XX/bug-report.md` | written by: `as-report-bug` · consumed by: **02, 03a** (and `as-synchronize-cycle`) | A bug report: expected vs. observed behavior, reproduction, found-in release, the affected cycle, the reproducing test (→ the `[RED]` of the fix), the bug material as files. Its **Status** field is `Recorded` → `Incorporated (cycle-NN, <phase>)` — written by the phase that incorporates it; without it one could not tell after a `/clear` whether it was built in. In a separate bugfix cycle it is `bugfix-01/`, with the `Suspended cycle` field naming where to return. |
| `suspended.md` | written by: `as-report-bug` · deleted by: `as-synchronize-cycle` | The suspension marker: the cycle is parked because a separate bugfix cycle runs first. While it stands, every phase skill **stops** (`context-check`) and `cycle-status` shows it; committed, so it survives the branch switch. |
| `manual-test-plan.md` | *(not a phase — `/as-manual-test-plan`, any time after 05)* | The manual test plan: `Environment and startup` (component, port, health endpoint, verbatim start/stop command), `Test data` (users with passwords, tokens, seed, cleanup — with the TC5 secret rule), `Automated tests` (the plan's machine-readable run table + the location of the results), `TG-NN` **manual test groups** (what we test · prerequisite · a step table with concrete expected results · a `curl` **and** a `.http` block · cleanup), `Not manually testable` (MT10: a justification + what covers it), `Coverage` (`DoD-NN → TG-NN`) and a `Change log`. **Two modes:** `Planned` (from the design, not verified against real code) or `As-built` (verified against the code — in case of a divergence the code wins). A deterministic gate: `manual-test-gate-check.py` (MG1–MG10). **Zero feedback:** neither 07 nor 09 gates on it, and no result file is produced. |
| `doc-sync-plan.md` | 08 | The per-file tickable plan of the `doc-sync-planner` for updating `docs-generated/` (what has to be done / no action + drift findings). The deterministic anchor of the execution **and** of resuming after an interruption (the main agent ticks it). |
| `doc-sync-questions.md` | 08 | The decision points and gate failures of the doc-sync (`Knn`). The main agent asks them one by one; on an open `[ ]` question the phase stops. We never delete, we only tick `[x]`. |

### 10.1 The handover between phases (`*-input-from-prev.md`)

**What problem it solves (IP1):** in a phase, information regularly surfaces that is **valuable but does not belong there** — too technical, too detailed, or simply the business of the next phase. Up to now the skills instructed that this be **deleted**: `02-write-spec` literally says that "if a sentence names a technology, a file name or a function → that belongs in the plan, delete it from the spec". So the information went into the bin, not into the next phase — and `03` then rediscovered it (or did not). These files give it **a destination instead of the bin**.

| File | Who may write into it | Who consumes it |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `spec-input-for-upcoming.md` | any phase of the cycle (`06` and `07` too), appended to the end of the file only — a detail-rich item meant for the **next cycle** | taken over by: `01` of the next cycle (chain: the file of the previous cycle; collecting: every open item of the other cycle folders) or its quick-flow (it asks: implement it, or copy it on); if the next cycle had already been taken up, its `02` directly from the source, following the roadmap pointer · consumed by: `02` of the target cycle |

All of them in the cycle's folder (`specs/cycle-NN-<name>/`). **One phase may write into several files** in the same run, if the information has to be spread out (e.g. a technical detail arising in 02 into `plan-input`, and the testing prerequisite following from it into `validate-input`). **06-implement** deliberately does not get its own: it reads `plan.md` and `tasks.md` anyway, so an implementation detail belongs there.

**Its biggest "feeder" is the coordinate filtering of 02 (KX).** What most often bleeds into the spec is **environment coordinates and procedure descriptions** (remote hosts, `localhost` ports, image names, deploy commands, complete deployment runbooks in the `Test specification` section), because they look like useful information. That is why `02-write-spec` runs a **mandatory filtering routine** — both when writing a new spec **and** when re-running on an existing one — that recognises these and **moves** them (it does not delete them) into `plan-input-from-prev.md`, leaving a symbolic reference in the spec (`{PUBLIC_BASE_URL}`). The delimitation in a single rule: **the endpoint path is a contract (spec), while the host / base URL / port / namespace / image / command is a coordinate (plan)**. `03a-write-code-plan` runs the mirror image of this: if the spec stayed too technical, it **lifts the data into the plan** and tells the user (it does not rewrite `spec.md`) — because `plan.md` has to be **self-contained**: the `test-runner` reads only that, so whatever is not there will never run.

**On the consuming side, a reference is not enough (dereferencing).** A handed-over item is often phrased at a high level of abstraction (*"build the image and push it to the registry by running `build.sh`"*). `03a-write-code-plan` **must not reproduce the abstraction level of the input**: if an item **references** a script, a procedure, an existing test or an external API, it has to **resolve the reference from the source** — the actual commands of the script, the registry host, the full JSON payload with every mandatory field — and write the concrete detail into `plan.md`, with the source indicated. For a large or scattered source it calls the `researcher` subagent, **asking for literal values**; the researcher received a narrow exception to its "never raw file content" rule for this (short, verbatim snippets: a command, a URL, a payload, a signature — but not a whole file, and a pointer instead of a secret). This is critical because `04`, `06` and the `test-runner` **no longer see the spec or the source**: whatever did not make it into `plan.md` does not exist for them.

**Item format** — a checkbox list, modelled on the question files, with the source indicated:

```md
- [ ] I01 — [the handed-over information] _(source: 02-write-spec)_
- [x] I02 — [the handed-over information] _(source: 01-add-cycles)_ → incorporated: plan.md "Planned changes"
- [x] I03 — [the handed-over information] _(source: 02-write-spec)_ → rejected: outside the scope of the cycle
```

**Rules:**

- **We never delete** — a closed item gets `[x]` + a one-line note (`→ incorporated: <where>` / `→ rejected: <why>`).
- **It does not block along the way**, but **no open item may remain when the phase is closed**: it is a mandatory point in the quality check of every consuming phase that every item has either been incorporated or **rejected with an explicit reason**. Stepping over it silently is forbidden — this is the safety net against a weaker model that would otherwise ignore the file.
- **It does not ask.** The boundary against `*-questions.md`: a **question** = "I do not know, you decide"; an **input-from-prev** = "I know, but it does not belong here". Whatever is also a question to be decided goes as a question into its own phase's `*-questions.md`.
- **No empty skeleton is created** — the file is only created if there is something to write into it; its absence is not a defect (the same principle as with `test-conventions.md`).
- **Whatever belongs not in the next phase but in a later CYCLE** goes into `specs/roadmap.md`, not here. And whatever is needed in **every future cycle** (a recurring test expectation) goes into `specs/test-conventions.md` — whose owner is `08-doc-sync`. **The exception is a detail-rich item meant for the next cycle** (a field list, an error case matrix, an example request / response, a verbatim constraint of the user): it goes into the `spec-input-for-upcoming.md` of the own cycle (to the end of the file, only if it is not in it yet), and into the roadmap a one-line pointer that does not repeat the detail; the one taking it over closes the item in the source and on the pointer (chain + collecting in `01`, the `02` of an already taken-up cycle follows the pointer).
- **The fix modes of the self-healing loops (05/07/09) ignore these files completely** — they neither read nor write them. Fix mode is a targeted correction for a `Must Fix` list; re-running the handover mechanism there would be nothing but cost and noise.
- **The read-only diagnosis of 05-analyze does watch them, though:** the `s2-coverage` round flags an open `[ ]` item of `spec-`/`plan-`/`tasks-input-from-prev.md` as a **coverage gap** (not `validate-input`, because its consumer runs afterwards). The `Must Fix` names **what was left out** of `spec.md`/`plan.md`/`tasks.md` — it does not ask for the ticking, since the fixer does not write these files.
- It does not touch **`quick-flow`**: that is three-phase, runs in one context, and has nothing to hand over between phases.

**The boundary between the roadmap entry and `spec-input-from-prev.md`.** The roadmap entry is a **summary**: the behaviour in one paragraph, the affected components, the prerequisite, the test criterion. The details of the `01` interview — a concrete error case, a field list, an example request/response, a business rule, the user's verbatim constraint — go into `spec-input-from-prev.md`, not into the roadmap; like the other handover files, the file comes into existence only if it has an item. **One item, one place:** an item that comes from an earlier cycle has one single place, the `Input from prev cycle` subsection of the roadmap entry — `01` does not copy it into the handover files. `02` decides when processing it: behaviour goes into `spec.md`; a technical detail it hands on into `plan-input-from-prev.md`, and closes the roadmap item with `[x] → handed on: plan-input-from-prev.md`.

**The inputs of `02` — which file is for what:**

| Input | What goes into it | Who writes it |
|---|---|---|
| the cycle entry of the roadmap | a summary: the behaviour in one paragraph, affected components, prerequisite, test criterion | `01` |
| the `Input from prev cycle` subsection of the entry | an item for this cycle that came up in any phase of an **earlier cycle** (this is its one place) | any phase, by appending only; for a cycle not yet added, `01` assigns it |
| `cycle-design-input.md` | the user's own free-text description of the cycle (expectations, a sketch, examples) | the user (or `01`, distilled from a brainstorm); no phase writes it |
| `spec-input-from-prev.md` | the details of the `01` interview that do not belong in the summary of the roadmap | `01`, only if it has an item |

The shared description of the mechanism lives in one place — `prompts/shared-hu/input-from-prev.md` — which the installer embeds **inline at build time** into the installed version of the referencing skills (`01`, `02`, `03`, `04`, `07`); the skill only writes its own, phase-specific part around the marker (what it reads, which files it may write into).

### 10.2 The tables of `plan.md`

The gates and the runner script read three tables of `plan.md` **by machine**. That is why the order and the content of their columns are fixed: a reworded header or a free-text cell is not "just style" but an error message from the gate or the runner. The three tables answer two questions and serve one execution task:

- **Did we plan everything the spec asked for?** (spec → plan) — the **Spec coverage** (10.2.2) and, at the level of capabilities, the Reverse coverage table read backwards.
- **Is there anything in the plan that nobody asked for?** (plan → spec) — the **Reverse coverage** (10.2.1). This is the protection against scope overrun and unrequested gold-plating: whatever cannot be traced back to the spec would reach development without a test and an acceptance condition.
- **What should the script run, and when?** — the **Machine-readable run table** (10.2.3).

| Table | Written by | Purpose | Read by |
|---|---|---|---|
| Reverse coverage | `03a` | plan → spec: every planned capability has a spec source | `analyze-gate-check.py` (`S3`, `SC2`, `SC3`, `C1`) at the close of `03a` and in `05` |
| Spec coverage | `03b` | spec → plan: every test case and `DoD-NN` of the spec maps onto at least one plan test case | `analyze-gate-check.py` (`C3`, `TS7`) at the close of `03b` and in `05` |
| Machine-readable run table | `03b` | the recipe of `run-tests.py`: which category runs with which command, where and in which phase | `run-tests.py`; `analyze-gate-check.py` (`TP4/b`, `PH1`, `EV2`–`EV5`); `07` (`RUN1`) |

The framework measures the normal direction (spec → plan) in **two places**: at the level of capabilities it reads the Reverse coverage table backwards (does a `[P-…]` section lead back to every `DoD-NN` — `C1`), at the level of tests it uses the Spec coverage (`C3`, `TS7`). Together they give the `DoD-NN → [P-…] → task` chain.

The examples come from an imaginary cycle: a reverse proxy gets route-level authorization (`<host>` and the names are placeholders).

#### 10.2.1 Reverse coverage — the scope gate (`SC1`)

**Role.** It says whether every capability of the plan has somebody's request behind it. If a row has no spec source, the capability must not enter the plan.

**Structure.** Two mandatory columns. The first is the `[P-…]` identifier of the planned change (not a serial number, not a bare title), the second is the spec source: a `DoD-NN`, a requirement or a place in `spec.md`. Test and supporting sections get a row too: `03a` writes the code-side rows, `03b` may add a new row (for example for test artifacts), but does not modify an existing one. If a section does not implement one requirement but serves others (a mock, a test environment, a helper script), the form of the second cell is: `supporting — <the supported DoD-NN, or a one-sentence reason>`. The gate accepts this as a source, but does not count it as covering a DoD point.

| Plan capability / section | Spec source |
|---|---|
| `[P-ROUTE-POLICY]` route-level authorization rules | DoD-01, DoD-02 |
| `[P-TOKEN-CLAIMS]` reading the token claims from the request | DoD-01 |
| `[P-ROUTE-CONFIG]` the configuration file of the route table | DoD-02 |
| `[P-DENY-LOG]` logging of the rejected requests | DoD-03 |
| `[P-ERROR-PAGE]` displaying the error page | `spec.md:58` |
| `[P-TEST-IDP]` a mock identity provider for the tests | supporting — needed for the tests of DoD-01 and DoD-02 |

A **third column** (for example `Reason`) is allowed, but it is meant for human readers only: of a row the gate reads nothing but the first two cells.

**If a row has no spec source, there are three ways — there is no fourth:**

1. **back to `02`:** the capability is needed, so ask for a `DoD-NN` point for it;
2. **out of scope:** you state in the goal of the plan that it is not built in this cycle, and take it out of the plan;
3. **a `plan-questions.md` question**, if you cannot decide.

**What the gate measures.** `S3`: does the first cell of the row carry the `[P-…]` identifier. `SC2`: does the second cell of every row name a spec source (or the supporting form above) — an empty cell, `—` or free text is not a source. `SC3`: is every `[P-…]` section of the Planned changes present in the table. `C1`: reading the table backwards, does a `[P-…]` section lead back to every `DoD-NN`. At the close of `03a` (`--plan-code-only`) and in `05` alike, a violation is a FAIL.

#### 10.2.2 Spec coverage (`TP1`)

**Role.** It says whether every test case and every `DoD-NN` point of the spec appears in the plan. This is needed because `test-runner` and `run-tests.py` read only `plan.md`: whatever did not make it over, nobody runs.

**Structure.** Three columns: `Spec source` · `Plan test case(s)` · `Level`.

| Spec source | Plan test case(s) | Level |
|---|---|---|
| DoD-01 — an unauthorized request gets a 403 | `TS-01`, `TS-02`, `TC-01` | integration |
| DoD-02 — the new route table is loaded | `TS-03` | unit |
| DoD-03 — the rejection ends up in the log | `TS-04`, `TC-02` | E2E |
| the error message also appears on the UI | `TS-05` | E2E (browser) |
| log rotation at the midnight switch | not automatable — manual `[CHECK]` in step 7 of the execution order | — |

**Rules.**
- The `Plan test case(s)` cell **must name at least one `TS-NN` scenario**. A `TC-…` alone is not enough: it is a table row, the `TS-NN` is the executable scenario.
- The `Level` is not a free choice: the nature of the behavior decides. What is observable on the user interface needs a **browser E2E** — an API-level E2E does not replace it.
- If a case is not testable in this cycle, the row **stays**, with a reason in the cell. It must not be left empty or omitted.
- The test structure of the spec is not copied over as free text: it is converted into `TS-NN` scenarios.

**What the gate measures.** `C3`: does every case and `DoD-NN` point of the spec appear in the table (`TP1`). `TS7`: does every row name at least one `TS-NN`.

#### 10.2.3 Machine-readable run table (`TP4`)

**Role.** The recipe of `run-tests.py`. If it is there, `07` runs the tests with a **script**, and the raw test log does not enter the LLM context; if it is missing, `07` falls back on the more expensive `test-runner` subagent and reports the gap to `03b`. The table is not new information: the same commands as in the scenarios, in machine form.

**Columns** (the order is fixed; the last two are optional, but both must be filled in a new plan):

| # | Column | Meaning | Pitfall |
|---|---|---|---|
| 1 | `Category` | a name from the category dictionary of the `Test execution` section of `conventions.md` | we do not invent new names: the results about the same thing would gather under two names |
| 2 | `Type` | `gyors` (fast: unit, integration, type check) or `nehéz` (heavy: E2E, regression) | the quick round runs only the fast rows, the heavy ones run only in a full round |
| 3 | `Precondition` | the command(s) before the run | several commands can be listed with `;`, **each runs in a separate shell** (a `;` inside quotes does not split); for a non-local environment the reachability probe goes here. **Only a command** may stand in it — the explanation goes outside the table, a pipe inside a command as `\|`; `run-tests.py --lint` and rule `PH2` of the gate check **every** row of the table, without the `Phase` filter. The `${VAR}` references resolve from the environment and from the `.alespec-secrets/` folder; one that is set nowhere stops the validation at its entry, before the round |
| 4 | `Command` | the verbatim command of the test, preferably with a machine reporter (`--reporter=junit`, `--junitxml=…`) | the counts and the names of the failed tests are then exact, not estimated |
| 5 | `Result file` | a path relative to the repo root | the script copies it into the round folder as evidence |
| 6 | `Format` | `junit` (recommended) or `text` | `text` counts from the output with a regex: weaker evidence |
| 7 | `Cleanup` | the command(s) after the run | **runs on failure too**; several can be given with `;` |
| 8 | `Environment` | `lokális` (local) or `remote` | see below |
| 9 | `Phase` | which phase runs it | see below |

**Placeholders.** There are two, with two different bases: `{round}` is the full round folder relative to the repo root (`specs/cycle-NN-<cycle-name>/test-report/validate/round-02`), `{phase}` is the phase folder relative to `test-report/` (`validate/round-02`). **Do not write `test-report/` before** `{round}`: the double prefix would build a recursive report tree, so `run-tests.py` stops with `exit 3`, without running anything.

**`Environment`.** Every run that calls even a single component that does not run on your own machine is `remote` (a container on your own machine is still `lokális`). In a non-local row the `Command` literally contains the target host — the target cannot hide in a config file — and the `Precondition` holds a reachability probe against the same host, so a deploy that never ran cannot turn green. `localhost` or `127.0.0.1` in a non-local row is `exit 4` (`EV5`): the green result would not be about the deployed component.

**`Phase`.** A comma-separated list, **filled in every row**:

| Value | Who runs it | When to mark it |
|---|---|---|
| `implement` | the developer loop of `06` (`--phase implement`) | a cheap, quick check during development that a broader category covers in the validation anyway |
| `validate` | the validation of `07`, and in the PR round these same rows | everything that proves the cycle green; an expensive category or one needing a deployed environment. The **`package-smoke`** belongs here too (local): it starts the built package (container image, runnable archive, binary) with the configuration of the deployment template — the variable names from the template, the secret values from `.alespec-secrets/` or trial values, never in the repo —, waits for the health check, then stops it |
| `dev-test` | the PR-less end of the cycle after the deploy (`--phase dev-test`) | a category running on the deployed system (typically `remote`); **valid only next to a filled deploy section**, otherwise `exit 3`. With a `ready` deploy at least one `dev-test` row is needed (in the plan or in the permanent set of `conventions.md`), or the plan states with a reason that `Dev-test: none` — then the health check is the evidence |

Rules: a test proving a `DoD-NN` is never `implement` only, because `07` joins on the evidence of the validation round; at least one category has the `validate` phase; with a `ready` deploy section a `package-smoke` row is needed (in the plan, or in the project-level table of `conventions.md`, which the cycle inherits), or a stated exception in the deploy section (`**package-smoke:** none — <who, when, why>`); an unknown value (for example a typo) is `exit 3`, without running. The old markings do not stop the run, but cannot be written into a new plan: an empty cell and `mindkettő` (both) run as `implement` + `validate` with a warning, the retired `post-merge` is skipped with a warning (and so is the row, if it has no other phase).

**Which test runs in which phase?** The `Phase` column is the **single source**: the header of a `TS-NN` scenario marks only the environment (`[local]` / `[remote]`) and carries no phase label, so there is nothing to compare and drift apart. The column is read by `run-tests.py` (the `--phase` filter), by the `PH1` rule of `analyze-gate-check.py` and by the `RUN1` rule of `validate-gate-check.py` (in a full round every `validate`-phase category of the plan must have run). A human sees it in the **validation report**: the step table prints the environment and the phase per category (e.g. `rest-e2e (remote · validate, dev-test)`). **Warning for the `remote` + `validate` pair (`EV11`):** if a non-local category runs in the `validate` phase, the validation checks the *already running* version — the plan must state that the target installation happens before the validation (`Planned changes` says so, or the `Precondition` checks the running version with the `Running version query` command), otherwise `analyze-gate-check.py` warns. The default phase of a `remote` category is `dev-test`. In a PR project the warning stays silent (there is no `dev-test`; the installation is the CI/CD's job). The single description of the installation parameters: [conventions.md: Deploy to the test environment](conventions.md#deploy-to-the-test-environment-the-installation-in-one-place); the `Deployment` subsection under the `Environment coordinates` section of the plan (`EV12`, in a project without PR submission) refers to it.

| Category | Type | Precondition | Command | Result file | Format | Cleanup | Environment | Phase |
|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `npm test -- --reporter=junit --outputFile={round}/unit.xml` | `unit.xml` | junit | — | lokális | implement, validate |
| rest-e2e | nehéz | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:e2e -- --reporter=junit --outputFile={round}/e2e.xml` | `e2e.xml` | junit | `./scripts/cleanup-seed.sh` | remote | validate |
| ui | nehéz | `curl -fsS https://<host>/health` | `PLAYWRIGHT_BASE_URL=https://<host> npx playwright test --reporter=junit` | `results.xml` | junit | — | remote | validate |
| smoke | gyors | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:smoke -- --reporter=junit --outputFile={round}/smoke.xml` | `smoke.xml` | junit | — | remote | dev-test |

**What the gate measures.** `TP4/b`: the columns follow the schema of the framework. `PH1`: the `Phase` cell is valid and explicit, there is a `validate` row, and a `dev-test` comes with a deploy section. `PH3`: in a project without PRs, with a `ready` deploy, `Must fix` if neither the machine table of the plan nor the permanent set of `conventions.md` gives a `dev-test` row, and the `Deployment` subsection of the plan does not state with a reason that `Dev-test: none — <reason>` either; with an `under construction` deploy it is silent. `PS1` (`run-tests.py --lint`): with a `ready` deploy, is there a `package-smoke` row or a justified exception — it runs at the closing of `03b`, in the gate of `05` and at the entry of the validation (`07`, `validate-quick-flow`), so a gap already stops the start of the validation. `EV2`–`EV5`: the target host and the probe of a non-local row. `RUN1`: at the end of the validation, did every category of the plan run (a skipped category is justified in the step table — only `round-log.py --skip-category` may write that row; a "skipped" row typed by hand is not an exemption).

**The related table.** The project-level table of the `Test execution` section of `conventions.md` uses the same column schema (the `Phase` there is `—`), is read by the same `run-tests.py`, and serves the runs outside the cycles — see [Living documents](living-docs.md), 11.3.

---

### 10.3 Drift files and the `Changes` log

A **content** change to the approved spec and plan (see [The full flow](full-flow.md) 4.6) is a numbered drift. The files live in the folder of the cycle, their format is fixed because a machine reads them (`drift-check.py`, `contract-guard.py`, `failure-counter.py`):

| File | When | What it holds |
|---|---|---|
| `spec-drift-NN.md` | if the change touches the spec — this opens the chain | header: `State` (`awaiting approval` → `approved` → `applied`, or `rejected`), `Document`, `Created by`, `Reason category`, `Affected documents` (only in the opening file), `DoD weakening`, `Approved by`; the `Justification` and the `Items` table (`affected identifiers`: `DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, `run-table: <Category>/<Phase>`) |
| `plan-drift-NN.md` | after incorporating the spec drift, or if the spec is not affected, this opens the chain | the same format |
| the `## drift-NN` section of `tasks.md` | after the plan drift | the tasks of the drift, continuing the existing numbering |
| `## Changes` (at the end of `spec.md` / `plan.md`) | at every incorporation | one drift per row: reason category, what changed, who approved it and when, the drift file |

The number is cycle-level, and it identifies one change, not one file (the next free one is given by `drift-check.py --next`; a rejected one is taken too). After the approval the change is incorporated in place in the document: for text and a `DoD` row with a `(drift-NN)` marker, for a table row without a marker (the log and the drift file tie it) — so `run-tests.py`, `dod-check.py` and the gates read the fresh state unchanged. `drift-check.py` tells whether there is a pending drift (then `06`, `07`, `08` and the end of the cycle do not start), and whether the incorporation is complete.

## 12. Question handling (spec-questions.md / plan-questions.md / tasks-questions.md / doc-sync-questions.md)

In the spec (02), plan (03) and tasks (04) phases the agent keeps its open questions in a separate file. `tasks-questions.md` primarily serves the fix mode of the 05 self-healing loop (but the normal 04 flow may reference it too). **08-doc-sync** follows the same pattern with `doc-sync-questions.md`: the decision points and the DS22 gate failures go here as `Knn`s, the main agent asks them one by one, and on an open `[ ]` question the phase stops (the subagent — `doc-sync-planner` — never asks directly).

**Structure:**
```md
# Cycle NN: <title> — Spec/Plan/Tasks questions

- [ ] K01 — [the text of the question]
- [x] K02 — [the text of the question] → [the decision / the answer in brief]
- [ ] K03 — [the text of the question] _(arose from K02)_
```

**Rules:**
- **One** question at a time is put in front of the user — the agent waits for the answer.
- We **never delete** from the list — a closed question is marked with `[x]`, and the decision is preserved.
- A new question goes to the end of the list with the next `Knn` number.
- The phase can only be closed if every question is `[x]` and the user has explicitly confirmed it.

**The question flow of the analyze loop (05):** the fixer subagents of the self-healing loop (`spec/plan/tasks-fixer`) also write questions **here** when a real decision is needed — but they **do not ask the user directly**. The question is put by the **orchestrator (05-analyze)**, in the dialogue with a **phase prefix**: `SPEC/K07`, `PLAN/K03`, `TASKS/K02` (in the files the question stays a plain `Knn` — the location of the file encodes the phase). Towards the user, every question gets a phase header: `[PHASE · iter n/max X · PHASE/Knn]`.

**Status transitions:**

| State | Condition |
|---------|----------|
| `Draft` | When the phase is started |
| `Open questions` | There is at least one `[ ]` question |
| `Ready for planning` / **`Ready for test planning`** / `Ready for tasks` / `Ready for implementation` | Everything `[x]` + the quality check passed + the user confirmed |

> **The status chain of `plan.md` has two steps (03a → 03b):** `Ready for planning` (the spec) → **`Ready for test planning`** (`03a` closes the code plan) → `Ready for tasks` (`03b` closes the test plan). `Ready for test planning` is **not** the end of the phase from the cycle's point of view: starting `04` with it is an error, and its entry gate (EG1) catches it.

**Loop markers (LC1).** When a self-healing loop reopens a document for correction, the status takes the phase-appropriate not-done value with a **suffix marker** (e.g. `Draft [analyze-loop]`, `Ready for implementation [validate-loop]`). The meaning of the marker is uniform: **fix mode is active** → the fixer steps the status automatically (without user confirmation; the user only steps in at the questions and at the final PASS), and the marker is at the same time the anchor for resuming after an interruption. At the closing (PASS / a clean review) it comes off; on abandonment (`max X` / 3 attempts / `max 5` / escalation) it stays on the document to signal the stuck state.

| Marker | Loop / reopened document | Fixer | Log |
|---|---|---|---|
| `[analyze-loop]` | 05-analyze / the design docs (`spec`/`plan`/`tasks`) | `spec`/`plan`/`tasks-fixer` | `analyze/analyze-report.md` (loop log) + `analyze/iter-NN/analyze-task.md` |
| `[validate-loop]` | 07-validate, `as-validate-quick-flow` / `tasks.md` | `implement-fixer` (test/Sonar/DoD) and `review-fixer` (`Must fix`) — both 06 fix mode, from the round's `validate-task.md` work list | `validate/validation-report.md` + `validate/failure-counter.json` |

---

## 13. A uniform `Done` status lifecycle

Every document gets its own phase-specific closing status when it is created (`spec.md` → `Ready for planning`, `plan.md` → `Ready for test planning`, then `Ready for tasks`, `tasks.md` → `Ready for implementation`), and then **moves to `Done` as soon as the validate (07) closes the cycle with a PASS**. This way the 08-doc-sync and the merge branch of the cycle end expect `spec.md`/`plan.md`/`tasks.md` uniformly in the `Done` status.

> **The status of a document and the state of the CYCLE are two different things.** The three documents stay `Done` after the merge — they really are finished. Whether the **cycle** is done is decided by the cycle end: without a PR the dev test (if the project has a deploy section, otherwise the merge), with a PR the PR round and the merge. Until then the roadmap row of the cycle gets no `✅` (on the PR path it gets it after the green result of the merge gate, before the merge, on the cycle's branch), and the generated `cycle-status.md` shows what is left. What comes after the merge (release, production) belongs to the project's CI/CD, outside the framework. So no gate that waits for `Done` is widened item by item.

---
