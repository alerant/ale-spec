# The artifact files of a cycle

← [Back to the main page](../../README.md) · [Page index](README.md)

## The artifact files of a cycle

Every cycle gets its own folder: `specs/cycle-NN-<cycle-name>/`

**In a training installation** (`--training-mode`) every Markdown file listed here, `specs/roadmap.md` and `conventions.md` start with a red warning block (`> [!CAUTION]` · "❗ **TRAINING MODE — DO NOT USE IN PRODUCTION.** …") — the phase-closing commit puts it in; the analysis leaves one or two iterations there (`iter-01`, after a fix `iter-02`), the validation at most two rounds (`round-01`–`round-02`), and if an item stayed open after round 2, `test-report/validate/training-accept.json` records the training acceptance — with it `/as-cycle-status` shows the validation as DONE (the cycle went on by the rule), not IN PROGRESS. See [Training mode](installation.md#training-mode---training-mode).

| File | Phase | Content |
|------|-------|----------|
| `spec.md` | 02 | Business behaviour, requirements, affected areas, mock strategy, Definition of Done. The DoD points are **checkbox list items** (`- [ ] **DoD-NN:** …` — the gate of `02` flags a row without a checkbox as an error), get a **stable `DoD-NN` identifier** and — strongly recommended — an **`· _evidence:_`** field (a test name / `cmd:` / `manual:`), from which 07 evaluates with a **machine join** using `dod-check.py`, without an LLM judgement. If a point can only be proven after the merge or the deploy, its line ends with the marking `[outside the cycle: <who verifies — CI / release / by hand>]`: such a point needs no scenario and no coverage row, `07` asks no evidence for it and does not require it ticked, and the closing message of the cycle lists who verifies it. The mandatory **`## Temporary structures`** section declares every compatibility version and feature flag the cycle introduces as a `TMP-NN` row (type · what · removal criterion · deadline, a date for a flag) — or states `no temporary structure`; every row also has a row in the `## Removal items` table of `specs/roadmap.md`, joined in both directions by the temporary-structures gate (`--temp-only`). The **`Assumptions (to approve)`** section before `Risks` holds the proposed defaults of the small points (`- [ ] FT-NN — <default> — <reason>`), which the user approves in one question, item by item; as long as there is a `- [ ] FT`, the spec is not `Ready for planning`, a rejected assumption becomes a question. The `Gate:` line of the header is the trace of the two machine checks run at the closing (`analyze-gate-check --paths-only, --temp-only — PASS (<date>)`); only a trace, no entry gate reads it. If a plugin instance ran on the `spec_sources` source anchor, the spec also carries a **`## Sources — business requirements`** subsection (per instance `- <instance>: <title> — <URL>` or `- <instance>: no source — <reason>`; in the two halves of `plan.md` likewise "Sources — design rules" and "Sources — test-writing rules"). |
| `spec-questions.md` | 02 | The open questions relating to the specification. The spec is only `Ready for planning` if there is no `- [ ]` here — and if you asked for an external review on it, the review accepted. A rejected assumption becomes a question here too. |
| `plan.md` | 03 | The technical execution plan, the affected components, the planned changes, the test/verification strategy. **Self-contained:** every test case and `DoD-NN` point of the spec is mapped onto a plan test case (the `Spec coverage` table), the recipes of `test-conventions.md` are physically copied in, the **environment preparation** (token acquisition, starting the stack, the build/deploy/rollback of an individual component, seeding) with verbatim commands, the mandatory **`## Environment coordinates`** section (component base URLs, ports, health endpoints, verbatim start/stop commands, example REST calls including the token acquisition, test and API users with their passwords, every parameter — without a placeholder or an empty cell, enforced by the plan gate; if the cycle runs nothing against an address, a single line instead of the table: `no running environment in this cycle`), the **configuration lifecycle** for every run mode (if the `Dev deploy` cell names a source injected at deploy time, with a `[P-…]` reference or the file of the existing deployment template — the gate checks this —, for a secret with the name in the `Required secrets` field of the deploy section), the **`Affects deployment`** field in the `Deployment` subsection (the subsection stands in the plan only if the project handles deployment: the dev deploy is `ready`, or the trial deploy is `needed` / `planned` / `ready`; `yes — <what changes>` / `no — <why a plain package swap is enough>`; the gate compares it, by the `## Deploy-affecting changes` table of `conventions.md`, with the `[P-…]` files matching the `files` patterns and the rows of the configuration lifecycle that trigger a `config` condition), next to `yes` the **`Deploy trial during validation`** decision (`yes | no — <reason>`, the User's answer; with `no` the trial deploy, the `package-smoke` and the dev deploy are skipped on the developer's machine), if the project asks for a dev deploy during validation, the **`Dev deploy during validation`** (`yes — <which condition>`) and the **`Dev configuration`** field (`<file or ConfigMap / Secret>` — the place of the values of the dev environment, with the covered parameters), beside it the optional **`The cycle deploys itself`** field (`yes — <when, how, which version>`, if the cycle deploys by itself; the confirmation of `09` then recommends skipping the deploy, and with `yes` an `Affects deployment: no` is a contradiction the gate flags) and the **reverse coverage** (a spec source for every plan capability) — before the closing, the full *Closing gate* is mandatory. The three tables read by machine — the **Reverse coverage**, the **Spec coverage** and the **`### Machine-readable run table (run-tests.py)`** — are described, with their structure, role and gates, in [The tables of `plan.md`](#the-tables-of-planmd). Also mandatory is the **`### Test scenarios`** section: one `TS-NN` block per test case with a `DoD-NN` reference, with `What we test` / `Prerequisite` / a step table / `Cleanup` rows — every row of the step table carries a **verbatim runnable call** and a **concrete, checkable expected result**, and for REST steps the block also carries the call in `.http` form (the hard floor of the gate rules out phrasings of the "runs successfully" kind). This is the primary source of the `TG-NN` groups of `as-manual-test-plan`. The **design** of the scenarios is driven by the scenario-design recipe (`shared-hu/test-scenario-design.md`): a dimension inventory for the count, the observation quartet for the content (a counted side effect, directly read state, a negative control), countability, proof of isolation, a calibration sample and a self-check before the closing. Every `[P-…]` entry carries a **`Purpose and rationale`** line (what will be true after the change, what trouble it eliminates, which `DoD-NN` it follows from), every row of the `Spec coverage` table names a `TS-NN` (the test cases of the spec have to be converted, not copied over as free text), and under every `#### <test file path>` heading stands the **test artifact data sheet** (`How to run` · `Fixtures and test data` · `Test cases`). The **`**Target environment:**`** field and the **`Environment`** column of the run table are mandatory: for a non-local category the target host stands **in the command**, the `Prerequisite` calls the same place with a reachability probe, and `localhost` is forbidden. **The architecture in the plan:** under `Goal and approach` there is **always** the `### Architecture in the cycle` subsection (per layer what the cycle gets, the main call chain, the consequence of the processing model — without a prescription the "The project prescribes no architecture; …" sentence said out loud, with the affected modules), and if `conventions.md` prescribes a layer table, every `[P-…]` entry carries a `Layer:` field (a layer name of the table, several layers with commas, `—` for a non-code entry). **The effect of a configuration key:** two more columns of the `Configuration lifecycle` table are `Effect` (what the key changes in the behavior — for a switch for both values) and `Proving test` (`TC-NN` / `TS-NN`, in the code plan still `→ 03b`); for a reference implementation (the `Reference implementation` field of the spec) a `Key parity` table (reference key · new key or `none — <reason>` · effect); the plan gate checks that the two new columns are filled and that the key parity is complete. Under `Risks and decision points` the **decision table** (`### Decisions and simpler alternatives`): next to every new layer, abstraction, dependency or deviating call, the rejected, simpler alternative and why it is not enough (or one `no such decision` row; the gate checks that the table exists and that every new dependency has a row). |
| `plan-questions.md` | 03 | The open questions of the design stage. The plan is only `Ready for tasks` if there is no `- [ ]` here — and if you asked for an external review on the whole plan, the review accepted. |
| `tasks.md` | 04 | A checkboxed task list (with `[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` markers — a marker is mandatory on every task; what they mean, with examples: [The markers of `tasks.md` — TDD](#the-markers-of-tasksmd--tdd)) + the prerequisite documents. For a destructive `[OPS]` operation affecting a shared environment, the approver and the rollback task are mandatory. **The plan link:** every task references the plan's stable `[P-…]` section identifier (not a serial number), a single primary source, with a sub-scope marker in the case of several tasks; the group headers list the plan IDs covered, and at the end of the file the reverse `Plan coverage` table (plan section → tasks) **and the `Test coverage` table** (every `TS-NN` scenario and every run-table category → creating task + running task, or a justification) are mandatory. **Entry gate:** the first step of the phase is actually running `analyze-gate-check.py --plan-only` — the status field of the plan is self-declared, and on a failing gate there is no tasks list. The command of a `[CHECK]` is the one-file command of the plan's test data sheet, and two `[CHECK]`s must not write with `>` into the same log file. **The test link:** every test-writing and test-running task refers to the plan's test case at the end of the line in the form `— test [TC-01]` / `— test [TS-03]`, and **every test to be run is a separate checkbox** — one `[CHECK]` runs exactly one identifier, with a test-filtering command. |
| `tasks-questions.md` | 04 | The open questions of the tasks stage (used mostly by the 05 fix mode). `tasks.md` is only `Ready for implementation` if there is no `- [ ]` here. |
| `cycle-design-input.md` | created by: 01 (for a priority cycle `as-add-cycle-before-current`, with the task and the `Suspended cycle` field — the cycle end knows from it where to return) · **filled in by: the user** · consumed by: **02, 03** (in the quick flow `as-quick-flow`) | The cycle design input: a free-form cycle specification written by the user in their own words (expectations, an outline, examples). 01 creates it as an empty template in the cycle folder and draws attention to it; **filling it in is optional**. If there is content in it, `as-write-spec` processes its **behavioural** part (next to the entry in `roadmap.md`, as a primary input), and `as-write-code-plan` reads it automatically and lifts its **technical/procedural** part — self-containedly — into `plan.md`. Neither phase rewrites the file. |
| `cycle-sources.md` | written by: 01 (the cycle opening, before the `cycle_open_sources` anchor; completed after the anchor), extended by: 02 (with the pages given for the spec) · read by: the instances of the source anchors | The cycle's machine-readable source list, only if an instance is bound to the `cycle_open_sources` anchor in the project and the User gave a Jira key or a page. Two tables: *Jira issues* (`\| key \| type \| title \| role \|`; the role is `main` · `child` · `linked` · `given` — one key gives one `main` row, a key list makes the first `main`, the rest `given`; the `child` and `linked` rows come from the result of the `jira` instance after the anchor) and *Given pages* (`\| URL \| title \| purpose \| phase \|`; the phase is `01` or `02`, an existing row is never rewritten). The Jira table is read by the `jira` plugin's `read` instance, the pages table by the `mcp` reader instances. It goes into git with the closing commit of `01`. The quick flow and the small-change path do not write it. |
| `spec-input-from-prev.md` | written by: 01 · consumed by: **02** | The handover between phases: behavioural details that came up in 01 but do not fit into the roadmap. Only if there is information to hand over. |
| `plan-input-from-prev.md` | written by: 01, 02 · consumed by: **03** | Technical/implementation details taken out of the spec or surfaced during the research. |
| `tasks-input-from-prev.md` | written by: 02, 03 · consumed by: **04** | Preparatory steps and ordering constraints for the task breakdown. |
| `validate-input-from-prev.md` | written by: 03, 04 · consumed by: **07** | Run prerequisites and operational knowledge for the validation (e.g. "a VPN is needed before starting the stack"). |
| `implement-input-from-prev.md` | written by: the training 05 · consumed by: **06** | Only in a training installation, with a training acceptance: the `Must fix` items the analysis left open, with the report's identifier, the suggested fix and the target phase. `06` handles those it can within the code, and names the rest in its closing message. |
| `spec-input-for-upcoming.md` | written by: any phase of the cycle (`06` and `07` too) · taken over by: `01` or quick-flow of the **next** cycle, for an already taken-up cycle its `02` | A detail-rich item meant for the **next cycle** (field list, error cases, example request / response). Appended to the end of the file, only if it is not in it yet; a one-line pointer into the roadmap. Only if it has an item. |
| `spec-input-from-next.md` | written by: 03a, 03b · consumed by: **02** | A send-back: a later planning phase found a gap in the spec, and wrote the reason here (what is missing, references, what it waits for). Created only with an item; the spec phase reopens on an open item. |
| `plan-input-from-next.md` | written by: 03b (for the code half), 04 · consumed by: **03a** or **03b**, by the target phase of the item | A send-back to one half of the plan, the same way. |
| `spec-pr-result-<N>.md` / `plan-pr-result-<N>.md` | written by: `as-external-review-create` (the header), `as-external-review-process` (the rounds, the acceptance, the rejection) · consumed by: the subject's phase — **02** (spec), **03a** / **03b** (plan) — for the incorporation of the items | The result file of an **external review** (PR / MR) requested on the complete spec or the whole plan, in the cycle folder: the header (state, PR, subject, target phase, review branch, the commit sent for review, previous PR), below it per round the digest of the comments and the `- [ ] Rnn` items. Created only on request; while the review is live, the status of the document is `Under PR review`, and the cycle is locked — see below, *External review of the spec and the plan*. |
| `analyze/analyze-report.md` | 05 | The cross-phase consistency report (`PASS` / `FAIL`), one chapter **per iteration** in the loop log: which six checks ran (duplication, ambiguity, underspecification, convention conflict, coverage, executability — the three semantic `as-analyzer` analyses, the `as-analyzer-exec` and the mechanical gate), the findings table (identifier · severity · what is wrong · target phase · whether the user asked for the fix), the fix and the executability checks. Severity has three levels: `Must fix` (blocking; the fix starts without a question), `Suggested` and `Nice to have` (the user decides on these). The closing chapter shows the coverage of the approved plan (generated by the gate). An iteration = one diagnosis + the user's decision + the fix. **Every analysis file lives in the cycle's `analyze/` subfolder.** |
| `analyze/iter-NN/analyze-task.md` | 05 | The **work list of one iteration**: the `Must fix` items and those whose fix the user asked for. The fixer subagents work exclusively from its open items, and the loop asks no questions within an iteration. Its only writer is the orchestrator. Next to it, `iter-NN/gate-findings.md` is the log of the mechanical gate. |
| `analyze/slices/` | 05 | The output of the mechanical gate's `--emit-slices`: the input of the three semantic `as-analyzer` analyses, as verbatim cut-outs of the design documents. It hides itself with a `.gitignore` and is not committed — a working file the user need not read. The files of the folder and the structure of a slice: [The slices of the analysis](self-healing-loops.md#the-slices-of-the-analysis-analyzeslices). |
| `imp-decision.md` | 06 | The implementation decision log: non-obvious solutions and the stops after the 3-attempt rule. |
| `test-report/implement/` | 06 | **An official phase folder.** It always contains `check-log.md`; if the `**Report phases:**` field of `conventions.md` lists `implement`, then also the reports of the closing state of 06 — the rows of the categories that ran in the phase (the same table, the same `report-gate-check.py` gate, with `--report-subdir test-report/implement`). If not, the evidence is given by the first FULL round of 07. The plugin answers of the `implement_check` anchor per attempt: `plugins/implement_check/attempt-NN/<instance>/` (those of the self-check of the `07` fixers in the round's `self-check/plugins/implement_check/…` subfolder, those of the small-change path under `test-runs/small-change/<UTC>/plugins/implement_check/…`). |
| `test-report/implement/check-log.md` | 06 | The append-only log of the `[CHECK]` runs: time, task, which attempt, mode (normal / validate-loop), the **command actually issued** and the counts (`X passed / Y failed / Z skipped`) — including the failed attempts. Without it, all that would remain from the implementation phase is the `- [x]` tick, which asserts the green but does not prove it (after a `/clear` the chat is gone). The row is written by `check-log-append.py`: it runs the `[CHECK]` command verbatim, reads the counts right after the run (also from a result file outside the round folder), and flags when the result file is older than the run or the runner says the test came from a cache; for a task-less fix the `Task` cell is `TFV` + the number of the failure description (`TFV02`). |
| `test-report/validate/failure-counter.json` | 07 · `as-validate-quick-flow` | The machine file of the failure counter, written by `failure-counter.py` (never edited by hand): at most **three fix attempts** on one shared counter, and the flag for an item that comes back after two fixes. A resumed run continues counting from it. The script gets the folder of the cycle and builds the path itself. |
| `test-report/validate/round-NN/code-review.md` | 07 | The code review report of the `as-reviewer` agent **per round**, in the round's folder (see above): a header (the state of the review, the round, what it looked at), a summary without codes, and three sections — `Must fix` (`MF-NN`, blocking), `Suggested` (`SG-NN`) and `Nice to have` (`NH-NN`) — with the items carrying no tick and no state: the fate of an item is shown by the `State` column of the findings table of the report. If the item comes from following a `DoD-NN` / spec sentence literally, or the correct fix would clash with it, the `[spec-conflict: DoD-NN]` marking stands at the end of the item — this becomes a drift, not a code fix against the `DoD`. The identifier stands as an identifier only at the start of the item line (`- **MF-NN** — …`); free text refers to closed items by the number of the round, without an identifier range — the machine reads the item lines. |
| `test-report/pr-validate/` | 09b · the PR round | The validation of the PR round: **the same set as `validate/`** (report, counter, `round-NN/` per round, `failed-validation-NN.md` on a halt), with its own numbering — the same skill runs (`as-validate`, in a quick-flow cycle `as-validate-quick-flow`), only into another folder. If the green local full round is for this same code, the round may be skipped: then only `skipped.md` stands here (which local round, which commit, the SHA of the main branch), and the merge gate reads the table of the last `validate/` round. |
| `test-report/dev-test/` | `as-merge-deploy-test` | The dev test of the PR-less cycle end, after the deploy (only with a `ready` deploy and `End-of-cycle dev test: yes`) — only the result of tests against the deployed instance (the environment of a `dev-test` row is not local) (the deploy parameters: [conventions.md](conventions.md#deploy-to-the-test-environment-the-installation-in-one-place)): `results.json`, the test reports of the categories that ran in the dev test (the report gate asks only for those), `deploy.log` and **`dev-test-report.md`** — the single human-readable report of the dev test: a header (the current result: `PASS` · `FAIL` · `skipped`, the number of attempts, the last update) and one `## Attempt N — <time> — <result>` block per attempt (what was deployed, where, with which tag, the `OK:` line of the main-branch check, the health-check result, the machine-written **Dev-test** section — per category the counts, the status, the failed items, the exit code, the link of `results.json` —, the line of the report gate, on a failure the **Rollback** line and a pointer: to the `validation-report.md` of the fix loop or to the failure description). A new attempt (the re-deploy after a green loop, a re-run of the cycle end) opens a new block, the earlier one does not change; the block and the machine-written parts are written by `run-tests.py`. **After an environment error** the user may skip the dev test with a reason: then an attempt block with the skip line (the reason, the link of the failure description), the header `skipped — <reason>`, the skip closes the failure description, and the cycle is merged without a dev test. `validation-report.md` in this folder is only the report of the fix loop. Produced only with a filled `## Deploy to the test environment` section. On a failure the evidence stays here, next to `diagnostics.log` (the output of `Failure diagnostics`, before the rollback), `rollback.log` (the output of the rollback command) and a `failed-validation-NN.md`. After a green dev test the skill writes the trace of the last successful deploy into the project's `.alespec-env/deploy.env` file (`DEPLOY_LAST_SUCCESS=<date> <version>`), and commits it with the evidence; the file lives outside the cycle folder, and while the line is missing, the next deploy is the first run of the chain. **On a failure it is a loop folder too:** the rounds of the fix loop go into `round-NN/` subfolders, the report is `validation-report.md`, the counter is `failure-counter.json` — the same set as in the `validate/` folder; in the `round-NN/dev-deploy/` folder of the rounds the dev deploy of the loop (with the bumped version), and every such deploy opens a new attempt block in `dev-test-report.md`, also writing the result into the root of the folder (the `dev-deploy.md` of the round points to the block); `diagnostics.log` is made before the loop, `rollback.log` only when the loop stops; `failed-validation-NN.md` is written only after the loop ran out, a non-fixable case or an environment error. |
| `test-report/merge-deploy-test/` · `test-report/create-pr/` · `test-report/merge/` | `as-merge-deploy-test` · `as-create-pr` · `as-merge` (in the central CI the close of the PR round) | The plugin answers of the anchors of the 09 phases: `plugins/<anchor>/<instance>/` (`before_deploy` and `after_deploy` per deployment: `plugins/<anchor>/attempt-NN/<instance>/`, where `NN` is the attempt number of the dev-test report; inside, `input.json`, `result.json` and the plugin's reports — for example the `message.json` of a `webhook` instance, the `issue.json` of a `jira` `read` instance). All three folders hide themselves from git (their own `.gitignore` is `*`): the phase no longer commits after the anchor, they stay on the developer's machine. **The evidence of the dev test stays in `dev-test/`**; `merge-deploy-test/` belongs to the phase's plugins ([Plugins](plugins.md#out-dir)). |
| `test-report/<folder>/failed-validation-NN.md` | written by: the validating skill · `as-merge-deploy-test` | A failure description when the validation or the dev test **waits for a human** (the three fix attempts ran out, or the failure cannot be fixed inside the loop): what failed, why the loop stopped, what it tried, which phase the fault may be in (`Suggested phase`: `06` for a code failure — a code-level decision —, `08` for a deviation of the generated documentation, the drift proposal `drift-NN` for a decision at the level of the spec / `DoD` and in the PR round — next to an open item marked `[spec-conflict]` it cannot be `06`, `validate-gate-check.py` guards it —, `tasks.md` in a quick-flow cycle; no phase for an environment failure and the drift limit — a human decides), and the copyable continuation command (at the drift limit, instead of a command, the open spec question, for a decision). The description does not address a design phase (`02`, `03a`, `03b`). An error of the approved spec and plan does not go here: it is a mechanical fix or a drift (see [Drift files and the `Changes` log](#drift-files-and-the-changes-log)). Its status goes `Open` → `Incorporated` (written by the receiving phase) → `Closed` (after the next green run). Numbering runs **per folder** and is never reused. The receiving phase reopens its own document and works from it; the validation itself never changes the status of the design documents. **The root cause:** the `Root cause` field of the header is `verified` (`How it was checked` names the output of a check in the evidence folder or a `file:line` — for a deployment failure typically the `deploy-snapshot.md` of the diagnostics: the names and keys of the environment variables and mounted sources of the deployed instance, without values) or `assumption` (then the first step of "How to continue" is verifying the cause); next to a predecessor the sentence "The cause of the prior one in this failure" (`the same` · `a different cause` · `not examined`) — the cause is not inherited. Before the commit the `failed-validation.py check` gate. |
| `test-report/validate/validation-report.md` | 07 · `as-validate-quick-flow` | The validation report on the developer's machine: one chapter per round (`## Round N`) with four sections — "Test steps" (one step = one row), "Findings" (with the `State` column: `new` · `open` · `closed` · `not fixing`), "Fixed items" (item by item what changed and in which file, checked against the files that changed) and "Round verdict" (after a fix with the fixers and the verdict of the two gates) —, each with an explaining line under it, and a summary at the end — written by `round-log.py`, taking the free text from the `close.json` / `fix-items.json` file of the round folder. In a re-validation after incorporating a failure description the `Re-validation` line of the header and the verdict of the first round name the incorporated failure description. The chapter opens by saying whether the round is a **full round** (every test, the full review, the DoD gate) or a **quick round** (the quick check after a fix: the fast tests, the failed item, the review of the fix); `PASS` can come from a full round, or — in a cycle without a product change — from a support-code round (only the quick tests). Also the anchor for an interrupted run. In an old cycle the report sits at the root of `test-report/`. |
| `test-report/validate/round-NN/` | 07 · `as-validate-quick-flow` | A separate folder per round with **all** the round's artifacts: the test reports (per the `## Test reporting` table of `conventions.md` — the rows of the categories that ran in the round), `results.json`, the plugin answers of the validation anchors (`plugins/<anchor>/<instance>/` — `before_validate` in the first, `validate_scan` in every, `after_validate` in the last round: with `input.json`, `result.json` and the plugin's reports, for Sonar for example `plugins/validate_scan/01-sonar-local/sonar-report.md`; the answer of a teardown in the `teardown/` subfolder; the anchor runner's state in `plugins/<anchor>/plugin-run.json`; [Plugins](plugins.md#out-dir)), the round's **review** (`code-review.md`: `MF-NN` `Must fix` · `SG-NN` `Suggested` · `NH-NN` `Nice to have`; in a quick round also the state of the previous round's items), the review of the tests (`test-review.md`, with `TMF-NN` items — at the end of a green full round, full flow only; in a quick round or a round with a failed step `validate-gate-check.py` fails), the input of the review (`review-input/review.diff` — the diff of the cycle without the files of the framework, written by `review-diff.py`; the folder hides itself from git, it is **not committed**, it can be produced again from the commits), the machine output of the write-scope gate after the fix (`scope-before.json`, `scope-after.json`), the free-text input of the round log (`close.json`: the findings, the DoD justification and the round's decision; after a fix `fix-items.json`: the fixers' `FIXED:` lines verbatim — the orchestrator writes them into a file, `round-log.py` gets the path of the file, not a command-line argument) and, after a failed round, the **work list of the fix** (`validate-task.md`). The folder number = the `## Round N` number; earlier rounds' folders are never overwritten. |
| `test-report/validate/round-NN/dev-deploy/` | 07 · `as-validate-quick-flow` | The evidence of the **dev deploy of the validation** (only in the full round of a cycle that affects the deployment, if the plan's trial decision is `yes`, and the project asks for it — `Dev deploy during validation: yes`, a `ready` deploy): `dev-deploy.md` (the exit code and the log link per step), `deploy.log`, `health.log`, the `results.json` and the log of the dev test, on a failure `diagnostics.log`, at a stop `rollback.log`; a `dev-deploy` row in the `results.json` of the round. Written by `run-tests.py --dev-deploy`. |
| `test-report/validate/round-NN/sandbox-log.md` · `round-NN/sandbox/` | 07 · `as-validate-quick-flow` | The evidence of the **trial deploy** (only in the full round of a cycle that affects the deployment, if the plan's trial decision is `yes`, with a `ready` trial deploy — the `sandbox` or the `local-cluster` mode): per subcommand (`down` · `up` · `smoke` · `diag` · `down`) the exit code and the tail of the output; `sandbox/result/` is the smoke result (preferably JUnit XML), on a failure `sandbox/diag/` holds the diagnostics (the log of the instance, the events of the target environment, the generated set, `deploy-snapshot.md`). The `sandbox` row in the `results.json` of the round (ran, failed, an environment error, or a stated skip with its reason). |
| `…/round-NN/results.json` | 06 · 07 · `as-merge-deploy-test` | The machine result of the round, written by `run-tests.py`: `started_at` (the start of the round — the report gate measures the freshness of the reports against it), `cycle` (`null` for an out-of-cycle run), `table_source`, **`commit`** (the `HEAD` SHA when the round started) and **`dirty`** (`true` if a **tracked** file had an uncommitted change — untracked files, e.g. the round's own reports, do not count), **`code_fingerprint`** (the fingerprint of the code of the cycle from the content of the worktree: the tracked files and the new files that are not gitignored, without `specs/`, `docs-generated/`, `test-runs/`, `README*`, the `.gitignore` files and the files of the framework), **`code_tree`** (the temporary git tree of the worktree — the differing files can be named from it) and **`fingerprint_version`** (the version of the formula of the fingerprint), then the `results` (the `formatum` field of a category entry is the `Format` cell of the run table, for example `junit` — this is how a result-uploading plugin sees which report it can read) and the `suggestions` per category. In a no-VCS project the fields of the code state are `null`. The PR-less cycle end and the skip of the PR round decide from it: if there is a fingerprint, they compare it with the code of `HEAD` — so a round that turned green on the uncommitted fixes of the fixing loop is valid as well, if the committed code is the same. If the `code_tree` is available in this repository, both sides are computed from the trees, with today's ignore rules: a path untracked at the time of the round, not in the commit, and ignored today is left out. Without the tree (a round made on another machine) the stored fingerprint decides; for a difference of a round made with the old formula, without `fingerprint_version`, the stop names this. `--append` stops with `exit 2` on a differing `cycle`/`table_source`/`commit`/`dirty`/`code_fingerprint`; for the fingerprint it names the differing files, and suggests adding an untracked file (typically a build output that is not gitignored) to `.gitignore`. |
| `ale-spec.version` | written by `cycle-status.py --write` (before the phase-closing commits), and the closing step of `08`, of the quick-flow and of `as-validate-quick-flow` (`alespec-version.py --stamp`) | Which ale-spec version the cycle was made with: one line each, `<phase>: <the line of /as-version>`. The first closed phase writes the first line; a later phase appends a line only if the version (branch, commit, uncommitted source, platform) differs from the last line — so it shows if you reinstalled the framework during the cycle, or a phase ran on another platform. With `alespec-install.json` missing, the line is `unknown version`, and the phase does not stop. Part of the phase-closing commit. |
| `version-bump.json` | `as-merge-deploy-test` / 09b / the version-bump step of the centralized CI (no-VCS: the closing step) | The trace of the version bump, written by `version-bump.py`: `from` · `to` · `step` (`MAJOR`/`MINOR`/`PATCH`, or `NONE` in a support-code cycle: no bump, `from` = `to`, `changed` empty) · the reason · the starting branch · the `changed` files. `--restore` works from it (e.g. after a failed validation or dev test), and in a no-VCS project it guards against a double bump. The version itself lives in the **`VERSION`** file at the project root (one line of semver), not here. |
| `bugfix-XX/bug-report.md` | written by: `as-report-bug` · consumed by: **02, 03a** (and `as-synchronize`; the `Suspended cycle` field by the closing message of the cycle end — `09`, `09a`, `09b`) | A bug report: the verdict (`real bug` · `expected behavior` · `duplicate`), the severity, the suspect code path (`file:line`), expected vs. observed behavior, reproduction, found-in release, the affected cycle, the reproducing test (→ the `[RED]` of the fix) and its **name** (`Reproducing test name`, as it stands in the test result — from it the summary of the cycle shows whether the fix is verified), the bug material as files. Its **Status** field is `Recorded` → `Incorporated (cycle-NN, <phase>)` — written by the phase that incorporates it; on a "not a bug" verdict `Closed — not a bug` (the phases do not read it); without it one could not tell after a `/clear` whether it was built in. In a separate bugfix cycle it is `bugfix-01/`, with the `Suspended cycle` field naming where to return. |
| `suspended.md` | written by: `as-report-bug`, `as-add-cycle-before-current` · deleted by: `as-synchronize` | The suspension marker: the cycle is parked because a bugfix or a priority cycle runs first — its name is in the `Bugfix cycle` / `Priority cycle` field, the ⏸ row of `cycle-status` shows it too, and the resync deletes the marker only if that cycle is closed on the main branch. While it stands, every phase skill **stops**: the entry script (`main-ahead-check.py`) checks it, in CI and without version control too, and `cycle-status` shows it; committed, so it survives the branch switch. |
| `specs/renumber-log.md` (under `specs/`, not in the cycle folder) | written by: `as-add-cycle-before-current` (`cycle-renumber.py`) · read by: the commit searches (`cycle_ids.py`), `roadmap-merge.py`, `cycle-open.py --list-open` | The renumbering log: append-only, the same on every affected branch. Per row the cycle inserted before the running cycle, the threshold (from it upwards every cycle not closed moves back by one) and the renamed folders and branches (old → new). From it the framework knows the old-numbered commits of a renumbered cycle, and with it the synchronization merges the roadmap. |
| `manual-test-plan.md` | *(not a phase — `/as-manual-test-plan`, any time after 05)* | The manual test plan: `Environment and startup` (component, port, health endpoint, verbatim start/stop command), `Test data` (users with passwords, tokens, seed, cleanup — with the secret rule: a real credential only as a pointer), `Automated tests` (the plan's machine-readable run table + the location of the results), `TG-NN` **manual test groups** (what we test · prerequisite, naming the environment rows it needs and the concrete test data · a step table with concrete expected results — a manual step never runs an automated test · a `curl` **and** a `.http` block · cleanup · optionally the automated tests that cover what HTTP does not show), `Not manually testable` (a justification + what covers it), `Coverage` (`DoD-NN → TG-NN`) and a `Change log`. **Two modes:** `Planned` (from the design, not verified against real code) or `As-built` (verified against the code — in case of a divergence the code wins). The heading of a `TG-NN` group names the covered `DoD-NN`s and the `TS-NN` scenarios it was built from. A deterministic gate: `manual-test-gate-check.py`. After the gate the `after_manual_test_plan` plugin anchor runs at every run (for example the `testmo` `cases` instance: the groups as manual test cases in Testmo, folder `<c>/plugins/after_manual_test_plan/run-NN/`). **Zero feedback:** neither 07 nor 09 gates on it, and no result file is produced. |
| `doc-sync-plan.md` | 08 | The per-file tickable plan of the `as-doc-sync-planner` for updating `docs-generated/` (what has to be done / no action + drift findings). The deterministic anchor of the execution **and** of resuming after an interruption (the main agent ticks it). |
| `doc-sync-questions.md` | 08 | The decision points and gate failures of the doc-sync (`Knn`). The main agent asks them one by one; on an open `[ ]` question the phase stops. We never delete, we only tick `[x]`. |
| `plugins/<anchor>/<instance>/` | 01–08 | The answers of the phases' plugin anchors (`input.json`, `result.json` and the plugin's reports; the anchor runner's state in `plugins/<anchor>/plugin-run.json`), committed to git with the phase's closing commit. Every `before_` and `after_` anchor and `doc_sync_scan` write here; the three review anchors (`spec_review`, `plan_code_review`, `plan_test_review`) per run and per attempt: `plugins/<anchor>/run-NN/attempt-NN/<instance>/`; the five source anchors (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) per attempt: `plugins/<anchor>/attempt-NN/<instance>/` — for example `plugins/cycle_open_sources/attempt-01/<instance>/`, `plugins/implement_sources/attempt-01/<instance>/` (their report is a source of the roadmap's cycle block, the spec / plan or the coding; the trace of `implement_sources` is the `## Sources — coding rules` subsection of `test-report/implement/check-log.md`). Exceptions: `analyze_scan` in the iteration's folder (`analyze/iter-NN/plugins/analyze_scan/<instance>/`), `implement_check` under `test-report/implement/`, the validation anchors in the round's folder (`round-NN/plugins/<anchor>/<instance>/`), the 09 anchors under `test-report/<phase>/` (see above). The anchors: [Plugins — the anchor reference](plugins.md#point-reference). |

### The handover between phases (`*-input-from-prev.md`)

**What problem it solves:** in a phase, information regularly surfaces that is **valuable but does not belong there** — too technical, too detailed, or simply the business of the next phase. Up to now the skills instructed that this be **deleted**: `02-write-spec` literally says that "if a sentence names a technology, a file name or a function → that belongs in the plan, delete it from the spec". So the information went into the bin, not into the next phase — and `03` then rediscovered it (or did not). These files give it **a destination instead of the bin**.

| File | Who may write into it | Who consumes it |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `implement-input-from-prev.md` — training installation only | the training **05**-analyze (with a training acceptance) | **06**-implement |
| `spec-input-for-upcoming.md` | any phase of the cycle (`06` and `07` too), appended to the end of the file only — a detail-rich item meant for the **next cycle** | taken over by: `01` of the next cycle (chain: the file of the previous cycle; collecting: every open item of the other cycle folders) or its quick-flow (it asks: implement it, or copy it on); if the next cycle had already been taken up, its `02` directly from the source, following the roadmap pointer · consumed by: `02` of the target cycle |

All of them in the cycle's folder (`specs/cycle-NN-<name>/`). **One phase may write into several files** in the same run, if the information has to be spread out (e.g. a technical detail arising in 02 into `plan-input`, and the testing prerequisite following from it into `validate-input`). **06-implement** deliberately does not get its own: it reads `plan.md` and `tasks.md` anyway, so an implementation detail belongs there.

**Its biggest "feeder" is the coordinate filtering of 02.** What most often bleeds into the spec is **environment coordinates and procedure descriptions** (remote hosts, `localhost` ports, image names, deploy commands, complete deployment runbooks in the `Test specification` section), because they look like useful information. That is why `02-write-spec` runs a **mandatory filtering routine** — both when writing a new spec **and** when re-running on an existing one — that recognises these and **moves** them (it does not delete them) into `plan-input-from-prev.md`, leaving a symbolic reference in the spec (`{PUBLIC_BASE_URL}`). The delimitation in a single rule: **the endpoint path is a contract (spec), while the host / base URL / port / namespace / image / command is a coordinate (plan)**. `03a-write-code-plan` runs the mirror image of this: if the spec stayed too technical, it **lifts the data into the plan** and tells the user (it does not rewrite `spec.md`) — because `plan.md` has to be **self-contained**: the `as-test-runner` reads only that, so whatever is not there will never run.

**On the consuming side, a reference is not enough (dereferencing).** A handed-over item is often phrased at a high level of abstraction (*"build the image and push it to the registry by running `build.sh`"*). `03a-write-code-plan` **must not reproduce the abstraction level of the input**: if an item **references** a script, a procedure, an existing test or an external API, it has to **resolve the reference from the source** — the actual commands of the script, the registry host, the full JSON payload with every mandatory field — and write the concrete detail into `plan.md`, with the source indicated. For a large or scattered source it calls the `as-researcher` subagent, **asking for literal values**; the as-researcher received a narrow exception to its "never raw file content" rule for this (short, verbatim snippets: a command, a URL, a payload, a signature — but not a whole file, and a pointer instead of a secret). This is critical because `04`, `06` and the `as-test-runner` **no longer see the spec or the source**: whatever did not make it into `plan.md` does not exist for them.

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

**The boundary between the roadmap entry and `spec-input-from-prev.md`.** The roadmap entry is a **summary**: the behaviour in one paragraph, the affected components, the prerequisite, the test criterion. The details of the `01` interview — a concrete error case, a field list, an example request/response, a business rule, the user's verbatim constraint — go into `spec-input-from-prev.md`, not into the roadmap (the exception is the full roadmap planning: a detail meant for a later cycle goes into the `Input from prev cycle` subsection of the target cycle's entry — `01` does not create the folder of another cycle); like the other handover files, the file comes into existence only if it has an item. **One item, one place:** an item that comes from an earlier cycle has one single place, the `Input from prev cycle` subsection of the roadmap entry — `01` does not copy it into the handover files. `02` decides when processing it: behaviour goes into `spec.md`; a technical detail it hands on into `plan-input-from-prev.md`, and closes the roadmap item with `[x] → handed on: plan-input-from-prev.md`.

**The inputs of `02` — which file is for what:**

| Input | What goes into it | Who writes it |
|---|---|---|
| the cycle entry of the roadmap | a summary: the behaviour in one paragraph, affected components, prerequisite, test criterion | `01` |
| the `Input from prev cycle` subsection of the entry | an item for this cycle that came up in any phase of an **earlier cycle** (this is its one place) | any phase, by appending only; for a cycle not yet added, `01` assigns it |
| `cycle-design-input.md` | the user's own free-text description of the cycle (expectations, a sketch, examples) | the user (or `01`, distilled from a brainstorm, with the success measures of the brainstorm — *How success shows*); no phase writes it |
| `spec-input-from-prev.md` | the details of the `01` interview that do not belong in the summary of the roadmap | `01`, only if it has an item |

The shared description of the mechanism lives in one place — `prompts/shared-hu/input-from-prev.md` — which the installer embeds **inline at build time** into the installed version of the referencing skills (`01`, `04`, `07`), and into `02`, `03a`, `03b` as a block loaded on demand (the skill reads its file in `alespec-blocks/` when it reads or writes a hand-over file); the skill only writes its own, phase-specific part around the marker (what it reads, which files it may write into).

### Sending back (`*-input-from-next.md`)

**What problem it solves:** a later planning phase often finds a gap where it is no longer its business to fill it — the test plan a test case missing from the spec, the task list a coordinate missing from the plan. So far the phase only said to run the earlier skill again; the earlier phase could not learn from anywhere why. These files record the reason.

| File | Who writes it | Who consumes it |
|---|---|---|
| `spec-input-from-next.md` | `03a`, `03b` | **02** |
| `plan-input-from-next.md` | `03b` (for the code half), `04` (for either half) | **03a** or **03b**, by the `target phase` field of the item |

**The course:**

1. The sender goes through its whole input first, and hands every gap over in **one** call of `input-from-next.py add` (one batch): the script writes the items at the end of the target file — source, target phase, what is missing (as a list, one per line), references (`DoD-NN`, `TS-NN`, `[P-…]`, the output of the gate), what it waits for — each with a machine line (`<!-- nx: <sender>→<target> batch=<n> -->`). The limit is counted by the script from these lines: per sender → target pair at most two batches (the first, and one more after the fix of the target phase), and a new batch only once the previous one is closed; over it the script refuses (`exit 1`) and prints the way out: the phase decides with an assumption (a closed question in its own `*-questions.md`), or asks the user one question with a recommendation. In a training installation there is no sending back at all.
2. It says into which file and with which identifier it wrote, gives the command of the target phase to copy, and stops. It does not commit its own half-done document — do not commit it and do not discard it either: the phase-closing commit of the target phase carries it (the working-tree check at the start of a phase does not commit then).
3. The target phase sees the open item as an open input: it reopens its document, works the gap in, closes the item to `[x]` with `input-from-next.py close` before its closing (`→ incorporated: …`, or with a reason and approval `→ rejected: …`), and its closing message gives the command of the sender.
4. While the item is open, the gate of the plan stops on it ([Quality gates](quality-gates.md)), and `/as-cycle-status` prints it too, with its command. An item without a machine line (written by hand) also stops the gate.

**A small gap is not a send-back.** If `03b` finds a small gap in the code half of the plan or in the spec (a table row, a coordinate, a marking, tightening a DoD or test-case sentence, without production code), it does not send it back: it shows the concrete change (current → new, a one-sentence reason), and writes it in itself on one approval. The trace is a closed question in `plan-questions.md`, for a spec fix in `spec-questions.md` ("fixed in place in `03b`"); then the gate of the code plan runs again, for a spec fix also the two machine checks of `02`, and the `Gate:` line of the spec gets a fresh stamp — without it the phase-closing commit of `03b` stops. A send-back is only due for a substantive change (a new production `[P-…]`, architecture, a new or dropped requirement), or if the user chooses so.

**The boundary of the two channels:** `*-input-from-prev.md` carries forward ("I know it, but it does not belong here"), `*-input-from-next.md` carries back ("it is missing, and it is not mine to fill"). The send-back lives only in the planning stage, until the analysis (`05`) closes; after that a change of the approved document is a drift.

```md
# Cycle 01: <title> — sent-back items

- [ ] N01 — source: 03b (test plan), 2026-10-13 · target phase: 02
  - **What is missing:**
    - there is no test case in the spec for `DoD-07`;
    - the expected result of `TS-12` cannot be decided ("runs successfully").
  - **References:** `DoD-07`, `TS-12`
  - **What the sender waits for:** the two test cases in the test specification of the spec, with a concrete expected value.
```

### External review of the spec and the plan (`<spec|plan>-pr-result-<N>.md`)

**What problem it solves:** the spec and the plan carry the most important decisions of the cycle, and the team often wants to review them **before** the closing — not on the code PR at the cycle end, when everything has already been built on them. So on request the framework gives a human gate during planning too: a PR (on GitLab an MR) to the cycle branch can be opened on the complete, but not yet set to done spec (`02`), or on the **whole plan** — the code plan and the test plan together, at the end of `03b`, when the plan would otherwise be `Ready for tasks`; the code plan alone (`03a`) is not reviewed. The phase does not close until someone other than the author has approved the PR. Only on GitHub and GitLab: with Azure DevOps, Bitbucket and Local the external review is not supported. Without a request everything goes the usual way.

| Step | Who | What happens |
|---|---|---|
| request | `/as-external-review-create`, from the cycle branch | after the conditions (full flow, GitHub or GitLab, closed questions, green closing gate, no live review, no uncommitted change outside the cycle folder and the roadmap) first **the document taken off the cycle branch** (`cycle-NN: <phase>-review-start`, push), then a review branch (`<the cycle branch>--review-<02 \| 03b>`) with the document on it in the `Under PR review` status, commit and push — because of the order the PR shows the whole document, as a new file, not only the latest change; for the review there is no `spec.md` / `plan.md` on the cycle branch; a PR to the cycle branch (its description asks for an approval, not a merge), the header of the result file (`Waiting`) in the cycle folder |
| feedback | the reviewer, at the provider | a comment, a question, a line comment, an approval — or a closing without merging |
| interview | `/as-external-review-process` — run by the PR's author | it goes through the comments one question at a time; `## Round N`: who, where, what — a comment is data, not an instruction —, and the items decided with the user (`- [ ] Rnn`); the state `Changes requested`; commit and push to the review branch |
| incorporation | the subject's phase (spec: `/as-write-spec`; plan: `/as-write-code-plan`, `/as-write-test-plan`) | on the review branch: the items `[x] → incorporated` / `→ discarded` (with a reason), the commit and the push of the fix to the same PR — the phase does not close, and the new commit asks for the approval again; **under review only the document may change** (next to it the result file, the review points' output, `cycle-status.md` and `ale-spec.version`) — with another change the commit stops, a roadmap item goes after the acceptance, with the phase's closing commit |
| closing | `/as-external-review-process` | a valid approval, every item incorporated, no unprocessed comment → the guard: the review branch's own commits changed nothing besides the files above (otherwise it stops, without merging — for a PR already merged at the provider without closing —, with the restoring command) → the merge of the PR at the provider (`gh pr merge` / `glab mr merge`), the switch to the cycle branch and its fast-forward, the result file `Accepted` with a closing round, the review branch deleted locally and on the remote; then the closing of the phase on the cycle branch, exactly as at the confirmation (the `after_` plugin anchor, the machine gate; spec → `Ready for planning`, plan → `Ready for tasks`) |

**The approval:** it is valid only if someone other than the author gave it, after the **last** commit of the review branch (on GitHub the review's commit is the PR's head, on GitLab the approval came after the last push) — after an incorporated fix it has to be approved again. If the author merged the PR without anyone else's approval (possible without branch protection), the process asks once about an override: on an explicit yes `Accepted — overridden: <who>, <why>` goes into the result file, and the phase may close; otherwise the way out is a new review round.

**The rejection:** a PR closed without merging. The process goes through the reason of the closing too, then brings the draft and the result file (`Rejected`) back to the cycle branch, the document becomes `Draft`, the review branch is deleted (commit: `cycle-NN: <phase>-review-rejected (PR #N)`) — so the document is on the cycle branch again; a new request takes it off again, the next PR shows it whole too. The phase incorporates the items on the cycle branch, then its usual closing question comes: done, or a new external review.

**The lock and the guards:** while the review is live (the result file `Waiting` or `Changes requested`, a review branch exists, or the document is `Under PR review`), the cycle is locked: the entry of every command (`main-ahead-check.py`) stops, and next to the PR it gives the `/as-external-review-process pr: <N>` command after a `/clear`. What passes: the process, the create, the subject's own phase (for the incorporation), the commands outside the cycle (`help`, `cycle-status`, `brainstorm`, `project-setup`, `small-change`, `export-doc`, `run-tests`) and `/as-add-cycles`: abandoning the cycle is the only way out besides the review round, and it closes the open PR too (`gh pr close` / `glab mr close`); `/as-report-bug` and `/as-add-cycle-before-current` stop as well. Without a result file a **request that stopped halfway** locks too (the document already taken off the cycle branch, but the review branch or the PR not made): every command stops, the subject's phase too, and it gives calling `/as-external-review-create` again — that goes on from where it stopped. `phase-commit.py` refuses the closing commit of `02` / `03b` while the review is not accepted, `HEAD` is not the cycle branch, the merge commit is not on the cycle branch, or an item is open ([Quality gates](quality-gates.md)).

```md
# PR review result — PR #12 (spec)

**Status:** Changes requested
**PR:** https://github.com/acme/shop/pull/12 (#12)
**Subject:** spec
**Target phase:** 02
**Review branch:** `feature/cycle-03-login--review-02`
**Commit sent for review:** `4f2a9c1`
**Previous PR:** —

## Round 1 — 2026-11-25

**PR state:** open
**Processed feedback:** `PRR_kwDO1`, `2051`

### Digest

- kiss-anna — `specs/cycle-03-login/spec.md:42` — `DoD-04` does not say after how many failed attempts the account locks → R01
- nagy-bela — general — the password reset is not part of this cycle → no change: the scope of cycle 05

### Items

- [ ] R01 — the lock threshold (5 failed attempts) into `DoD-04` (← kiss-anna)
```

### The tables of `plan.md`

**The `TLS connections` table and the `HTTP exceptions` list.** Under `Environment coordinates`, if the project says `HTTPS everywhere: yes` (or any address of the plan is `https://`): one row per connection, **the mocks and the helper components too** — `ID` (`TLS-NN`) · `Direction` (in / out) · `Target (host:port)` · `CA source` · `Certificate verification` (on / off + the key of the switch and its default) · `Hostname check` · `mTLS` (none / the source of the client certificate) · `Source at deploy time` (Secret / ConfigMap / file — compared with the configuration lifecycle table) · `Locally` (`local-tls.py` / the project's tool). A cell that is not relevant may be empty or `—`. The test plan may plan a positive and a negative `TS-NN` for every row (`**TLS:** TLS-NN positive|negative`) — the gate suggests it, it is not mandatory. A connection the project does not build (the platform's own component) stays a row too, and its `Locally` cell says `— (not exercisable: <reason>)`: for such a row the plan neither asks nor suggests a test pair, and the row is enough for the "every `https://` address in the table" rule; without a reason the marking is `Must fix`. If the `Locally` cell is empty, or `—` without the marking, the gate of the code plan gives a suggestion, so the question comes up already in `03a`. The `HTTP exceptions` list (`- <host:port or component> — <reason>`) is for the components that cannot do HTTPS. The test half has its own list: the `HTTP exceptions (tests)` subsection under `E2E infrastructure`, with the same lines — the test-plan phase writes it when a local mock or helper server runs without TLS (typically the address of a lifted test recipe); the test plan does not touch the code plan's list. Every other `http://` address is `Must fix` — one in the test part for the test plan, the others for the code plan. The links of the `Sources — …` subsections and the `- <instance>: <title> — <URL>` reference lines are not targets: with `HTTPS everywhere: no` only a real service address makes the table mandatory.

The gates and the runner script read three tables of `plan.md` **by machine**. That is why the order and the content of their columns are fixed: a reworded header or a free-text cell is not "just style" but an error message from the gate or the runner. The three tables answer two questions and serve one execution task:

- **Did we plan everything the spec asked for?** (spec → plan) — the **[Spec coverage](#spec-coverage)** and, at the level of capabilities, the Reverse coverage table read backwards.
- **Is there anything in the plan that nobody asked for?** (plan → spec) — the **[Reverse coverage](#reverse-coverage--the-scope-gate)**. This is the protection against scope overrun and unrequested gold-plating: whatever cannot be traced back to the spec would reach development without a test and an acceptance condition.
- **What should the script run, and when?** — the **[Machine-readable run table](#machine-readable-run-table)**.

| Table | Written by | Purpose | Read by |
|---|---|---|---|
| Reverse coverage | `03a` | plan → spec: every planned capability has a spec source | `analyze-gate-check.py` at the close of `03a` and in `05` |
| Spec coverage | `03b` | spec → plan: every test case and `DoD-NN` of the spec maps onto at least one plan test case | `analyze-gate-check.py` at the close of `03b` and in `05` |
| Machine-readable run table | `03b` | the recipe of `run-tests.py`: which category runs with which command, where and in which phase | `run-tests.py`; `analyze-gate-check.py`; the validation gate of `07` (`validate-gate-check.py`) |

The framework measures the normal direction (spec → plan) in **two places**: at the level of capabilities it reads the Reverse coverage table backwards (does a `[P-…]` section lead back to every `DoD-NN`), at the level of tests it uses the Spec coverage. Together they give the `DoD-NN → [P-…] → task` chain.

The examples come from an imaginary cycle: a reverse proxy gets route-level authorization (`<host>` and the names are placeholders).

#### Reverse coverage — the scope gate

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

**What the gate measures.** Four things: does the first cell of the row carry the `[P-…]` identifier; does the second cell of every row name a spec source (or the supporting form above) — an empty cell, `—` or free text is not a source; is every `[P-…]` section of the Planned changes present in the table; and, reading the table backwards, does a `[P-…]` section lead back to every `DoD-NN`. At the close of `03a` (`--plan-code-only`) and in `05` alike, a violation is a FAIL ([Troubleshooting](troubleshooting.md) explains the identifiers in the output).

#### Spec coverage

**Role.** It says whether every test case and every `DoD-NN` point of the spec appears in the plan. This is needed because `as-test-runner` and `run-tests.py` read only `plan.md`: whatever did not make it over, nobody runs.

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

**What the gate measures.** Whether every case and `DoD-NN` point of the spec appears in the table, and whether every row names at least one `TS-NN`.

#### Machine-readable run table

**The `Preparation` column (the machine table and the project table of `conventions.md`, at the end of the table, recognized from the header).** It prepares: bringing the stack up, building the package — for the heavy categories one runnable script; `Prerequisite` from now on only checks (a reachability probe). A failure of the preparation or of the prerequisite is an environment error (`ENV`, `exit 4`), not a test failure; `Cleanup` runs then too. An old table without the column stays valid with the old meaning (the lint suggests moving it); the lint also checks that a referenced script exists and is runnable (the planning gate accepts a script that does not exist yet if the plan or a task creates it; `run-tests.py --lint` before running does not), and the preparation of the `package-smoke` row. `06` runs once at the end of the phase the rows it wrote or changed in the phase.

**The `Working directory` column (the machine table and the project table of `conventions.md`, at the end of the table, recognized from the header).** The row's commands run from this folder, relative to the repository root; empty or `—` = the root (so an old table without the column runs unchanged). The `Result file` path is relative to the working directory, `{round}` resolves to an absolute path. `run-tests.py --lint` flags a folder that does not exist. The cycle that builds the build system (`**The cycle builds the build system:** yes` in the plan's header) writes the **real** command of the `planned — …` row into the table; a `planned` row cannot stand in the machine table of the plan.

**Role.** The recipe of `run-tests.py`. If it is there, `07` runs the tests with a **script**, and the raw test log does not enter the LLM context; if it is missing, `07` falls back on the more expensive `as-test-runner` subagent and reports the gap to `03b`. The table is not new information: the same commands as in the scenarios, in machine form.

**Columns** (the order is fixed; the last two are optional, but both must be filled in a new plan):

| # | Column | Meaning | Pitfall |
|---|---|---|---|
| 1 | `Category` | a name from the category dictionary of the `Test execution` section of `conventions.md` | we do not invent new names: the results about the same thing would gather under two names |
| 2 | `Type` | `gyors` (fast: unit, integration, type check) or `nehéz` (heavy: E2E, regression) | the quick round runs only the fast rows, the heavy ones run only in a full round |
| 3 | `Precondition` | the command(s) before the run | several commands can be listed with `;`, **each runs in a separate shell** (a `;` inside quotes does not split); for a non-local environment the reachability probe goes here. **Only a command** may stand in it — the explanation goes outside the table, a pipe inside a command as `\|`; `run-tests.py --lint` and the plan gate check **every** row of the table, without the `Phase` filter. The `${VAR}` references resolve from the environment and from the `.alespec-secrets/` folder; one that is set nowhere stops the validation at its entry, before the round |
| 4 | `Command` | the verbatim command of the test, preferably with a machine reporter (`--reporter=junit`, `--junitxml=…`) | the counts and the names of the failed tests are then exact, not estimated |
| 5 | `Result file` | a path relative to the repo root; it may be a glob (`target/surefire-reports/TEST-*.xml`) | the script copies it into the round folder as evidence — a glob: every fresh match under its own name into the category's subfolder (`<round>/<category>/`, so two categories with the same pattern never read each other's files), the counts summed |
| 6 | `Format` | `junit` (recommended) or `text` | `text` counts from the output with a regex: weaker evidence; it records the per-test lines of `unittest -v`/`pytest -v` by name too (the test-name evidence of a DoD point can be proven from them) |
| 7 | `Cleanup` | the command(s) after the run | **runs on failure too**; several can be given with `;` |
| 8 | `Environment` | `lokális` (local) or `remote` | see below |
| 9 | `Phase` | which phase runs it | see below |

**Placeholders.** There are two, with two different bases: `{round}` is the full round folder relative to the repo root (`specs/cycle-NN-<cycle-name>/test-report/validate/round-02`), `{phase}` is the phase folder relative to `test-report/` (`validate/round-02`). **Do not write `test-report/` before** `{round}`: the double prefix would build a recursive report tree, so `run-tests.py` stops with `exit 3`, without running anything.

**`Environment`.** Every run that calls even a single component that does not run on your own machine is `remote` (a container on your own machine is still `lokális`). In a non-local row the `Command` literally contains the target host — the target cannot hide in a config file — and the `Precondition` holds a reachability probe against the same host, so a deploy that never ran cannot turn green. `localhost` or `127.0.0.1` in a non-local row is `exit 4`: the green result would not be about the deployed component.

**`Phase`.** A comma-separated list, **filled in every row**:

| Value | Who runs it | When to mark it |
|---|---|---|
| `implement` | the developer loop of `06` (`--phase implement`) | a cheap, quick check during development that a broader category covers in the validation anyway |
| `validate` | the validation of `07`, and in the PR round these same rows | everything that proves the cycle green; an expensive category or one needing a deployed environment. The **`package-smoke`** belongs here too (local): it starts the built package (container image, runnable archive, binary) with the configuration of the deployment template — the variable names from the template, the secret values from `.alespec-secrets/` or trial values, never in the repo —, waits for the health check, then stops it |
| `dev-test` | the PR-less end of the cycle after the deploy, and, if the project asks for it, the dev deploy of the validation (`--phase dev-test`) | a category running on the deployed system (typically `remote`); **valid only next to a `ready` deploy**, otherwise `exit 3`. With a `ready` deploy at least one `dev-test` row is needed (in the plan or in the permanent set of `conventions.md`), or the plan states with a reason that `Dev-test: none` — then the health check is the evidence |

Rules: a test proving a `DoD-NN` is never `implement` only, because `07` joins on the evidence of the validation round; at least one category has the `validate` phase; with a `ready` deploy a `package-smoke` row is needed (in the plan, or in the project-level table of `conventions.md`, which the cycle inherits), or a stated exception in the deploy section (`**package-smoke:** none — <who, when, why>`) — in a cycle that affects the deployment only if the plan's trial decision is `yes`; an unknown value (for example a typo) is `exit 3`, without running. The old markings do not stop the run, but cannot be written into a new plan: an empty cell and `mindkettő` (both) run as `implement` + `validate` with a warning, the retired `post-merge` is skipped with a warning (and so is the row, if it has no other phase).

**Which test runs in which phase?** The `Phase` column is the **single source**: the header of a `TS-NN` scenario marks only the environment (`[local]` / `[remote]` — where the test runs: a read-only manual scenario started from the local machine with a local CLI, for example `glab` or `kubectl get`, is `[local]` even against a remote system; for an automated, logging scenario the rule of the `Environment` column holds) and carries no phase label, so there is nothing to compare and drift apart. The column is read by `run-tests.py` (the `--phase` filter), by `analyze-gate-check.py` and by `validate-gate-check.py` (the latter checks that in a full round every `validate`-phase category of the plan has run). A human sees it in the **validation report**: the step table prints the environment and the phase per category (e.g. `rest-e2e (remote · validate, dev-test)`). **Warning for the `remote` + `validate` pair:** if a non-local category runs in the `validate` phase, the validation checks the *already running* version — the plan must state that the target installation happens before the validation (`Planned changes` says so, or the `Precondition` checks the running version with the `Running version query` command), otherwise `analyze-gate-check.py` warns. The default phase of a `remote` category is `dev-test`. In a PR project the warning stays silent (there is no `dev-test`; the installation is the CI/CD's job). The single description of the installation parameters: [conventions.md: Deploy to the test environment](conventions.md#deploy-to-the-test-environment-the-installation-in-one-place); the `Deployment` subsection under the `Environment coordinates` section of the plan (in a project without PR submission) refers to it.

| Category | Type | Precondition | Command | Result file | Format | Cleanup | Environment | Phase |
|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `npm test -- --reporter=junit --outputFile={round}/unit.xml` | `unit.xml` | junit | — | lokális | implement, validate |
| rest-e2e | nehéz | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:e2e -- --reporter=junit --outputFile={round}/e2e.xml` | `e2e.xml` | junit | `./scripts/cleanup-seed.sh` | remote | validate |
| ui | nehéz | `curl -fsS https://<host>/health` | `PLAYWRIGHT_BASE_URL=https://<host> npx playwright test --reporter=junit` | `results.xml` | junit | — | remote | validate |
| smoke | gyors | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:smoke -- --reporter=junit --outputFile={round}/smoke.xml` | `smoke.xml` | junit | — | remote | dev-test |

**What the gate measures.** Whether the columns follow the schema of the framework. Whether the `Phase` cell is valid and explicit, there is a `validate` row, and a `dev-test` comes with a `ready` deploy. In a project without PRs, with a `ready` deploy and `End-of-cycle dev test: yes`, `Must fix` if neither the machine table of the plan nor the permanent set of `conventions.md` gives a `dev-test` row, and the `Deployment` subsection of the plan does not state with a reason that `Dev-test: none — <reason>` either; with any other deploy status it is silent. `run-tests.py --lint` checks whether, with a `ready` deploy, there is a `package-smoke` row or a justified exception (not with the `no` trial decision of a cycle that affects the deployment) — it runs at the closing of `03b`, in the gate of `05` and at the entry of the validation (`07`, `validate-quick-flow`), so a gap already stops the start of the validation. For a non-local row, whether the target host stands in the command and has a reachability probe. And at the end of the validation `validate-gate-check.py` checks whether every category of the plan ran (a skipped category is justified in the step table — only `round-log.py --skip-category` may write that row; a "skipped" row typed by hand is not an exemption).

**The related table.** The project-level table of the `Test execution` section of `conventions.md` uses the same column schema (the `Working directory` column at the end of both, empty = the root; the `Phase` there is `—`), is read by the same `run-tests.py`, and serves the runs outside the cycles — see [Living documents: running tests outside a cycle](living-docs.md#test-runs--running-tests-outside-a-cycle-as-run-tests).

---

### The markers of `tasks.md` — TDD

Every task line of `tasks.md` starts with **one** marker. The marker says **what kind of work** the task is — not whether it is done (that is the `- [ ]` / `- [x]` box at the start of the line: `06` ticks it when the task is finished). The four markers:

| Marker | What the task does | When we use it |
|---|---|---|
| `[RED]` | **Writes a test** — the test comes before the code, so it **fails** first (the test runner shows it red). | Every test written or an existing test updated. |
| `[GREEN]` | **Writes code or configuration** — what makes the test **pass** (turn green), or preparation work that has nothing to measure in advance. | Every change of a source, configuration or build file. |
| `[CHECK]` | **Verifies** — runs a command that can be run as written: one test, or at the end of a group a build, a typecheck, a lint. | One separate line for every test to run, and at least one at the end of every group. |
| `[OPS]` | **Performs an operation** that is not an edit of the repository's files (a server, a database, an environment). | Only for an operation outside the repository; whatever writes a repository file is never `[OPS]`. |

**The point of TDD (test-driven development):** a test describes the behaviour first, and the code is written only after it. The order: **red → green → check.**

1. `[RED]` — you write the test. There is no code yet, so the test fails. This proves the test really measures what it should: if it passed already, it would check nothing.
2. `[GREEN]` — you write the code that makes the test pass.
3. `[CHECK]` — you run the test; the green result is the evidence.

**The rules in one place:**

- Every task line has **exactly one** marker.
- Every `[RED]` is followed by a `[GREEN]` that turns its test green — but **not every `[GREEN]` needs a `[RED]` before it**: preparation work (a package skeleton, a dependency, a configuration key, the first README of a new component) has no test that could fail in advance.
- One `[GREEN]` may turn the tests of several `[RED]` tasks green (one function, several tests).
- **Every test to run is a separate `[CHECK]` line**, with exactly one test id (`— test [TC-01]`) and a filtering command — not one "run all the tests" line.
- **Every group ends with a `[CHECK]`.** Where there is no test, the closing `[CHECK]` is a build, a typecheck or a lint — so `[GREEN]` work without a test is not left unchecked either.
- The `⟂` sign at the end of a line means two tasks can be done **in parallel** — details and examples below, in *Parallel tasks*.

**Example 1 — one function, two tests.** The classic case: two tests, one implementation, two checks.

```
## Group 1 — the slugify function  (plan [P-SLUGIFY], [P-TEST-SLUGIFY])
- [ ] T001 [RED]   Write the lower-casing test — `tests/test_textkit.py` — test [TC-01]
- [ ] T002 [RED]   Write the space → hyphen test — `tests/test_textkit.py` — test [TC-02]
- [ ] T003 [GREEN] Implement the slugify function — `src/textkit/__init__.py`
- [ ] T004 [CHECK] Run: `python3 -m unittest tests.test_textkit -k test_lowercase` — test [TC-01]
- [ ] T005 [CHECK] Run: `python3 -m unittest tests.test_textkit -k test_spaces` — test [TC-02]
```

T003 alone turns the tests of T001 and T002 green; the two `[CHECK]` lines prove it test by test.

**Example 2 — preparation without a test.** Here the `[GREEN]` stands at the top of the list, without a `[RED]`: the skeleton of a new package and a configuration key. The group's closing `[CHECK]` is a typecheck.

```
## Group 1 — the skeleton of the report module  (plan [P-REPORT-SKELETON])
- [ ] T001 [GREEN] Create the `src/report/` package (`__init__.py`, empty modules) ⟂ T002
- [ ] T002 [GREEN] Add the `REPORT_DIR` key to `config/default.toml` ⟂ T001
- [ ] T003 [CHECK] Run: `python3 -m mypy src/report`
```

If a `[GREEN]` implements **behaviour** (a function, an endpoint) and there is no `[RED]` before it, that is a mistake: the test is missing. Preparation is different — there is nothing to measure on it yet.

**Example 3 — a bug fix.** First a test that **reproduces** the bug (it fails now, because the bug is there), then the fix.

```
## Group 1 — the empty-input bug  (plan [P-FIX-EMPTY])
- [ ] T001 [RED]   Write the test: for an empty text slugify returns an empty text (today it raises) — test [TC-05]
- [ ] T002 [GREEN] Fix the empty-input branch of slugify — `src/textkit/__init__.py`
- [ ] T003 [CHECK] Run: `python3 -m unittest tests.test_textkit -k test_empty` — test [TC-05]
```

**Example 4 — a browser (UI) E2E test: the exception.** A test written for the user interface runs on the finished interface; it cannot fail in advance. So here the test-writing task is `[GREEN]` too, and it comes **after** the interface.

```
## Group 2 — the sign-in page  (plan [P-LOGIN-PAGE], [P-TEST-LOGIN-E2E])
- [ ] T010 [GREEN] Build the sign-in page — `web/src/pages/Login.tsx`
- [ ] T011 [GREEN] Write the sign-in E2E test (for the finished page) — `e2e/login.spec.ts` — test [TC-08]
- [ ] T012 [CHECK] Run: `npx playwright test e2e/login.spec.ts --grep "successful sign-in"` — test [TC-08]
```

**Example 5 — an operation outside the repository.** An `[OPS]` task does not edit a file; it performs an operation in an environment. In a shared environment the approval and the rollback are separate tasks too.

```
## Group 3 — the test database  (plan [P-TEST-DB])
- [ ] T020 [OPS]   Ask for approval to extend the dev database schema (shared environment)
- [ ] T021 [OPS]   Run the migration on the dev database: `./db migrate --env dev`
- [ ] T022 [OPS]   Roll back if T021 fails: `./db rollback --env dev`
- [ ] T023 [CHECK] Run: `./db status --env dev` (the schema version is the new one)
```

#### Parallel tasks (`⟂`)

**What does it mean?** The `⟂ Tkkk` at the end of a line says: this task and `Tkkk` **can be done at the same time** — the implementer (`06`) may edit the two in one step, in parallel, without waiting for one of them to finish. Without it, the tasks are done in order, one after the other.

**When is it mandatory?** Within a group, for the `[RED]` and `[GREEN]` tasks, when two conditions hold together:

1. **The file sets of the two tasks do not overlap** — no file is written by both.
2. **There is no dependency between them** — neither uses, runs or reads what the other creates or changes now.

Then the marking is **mandatory**. Leaving it out is the exception: one line goes under the group heading, with a half-sentence reason — `No parallel tasks: <reason>` (e.g. "`RedisConfig` uses `RedisProperties`"). The machine gate makes a suggestion (it does not stop) if in a group at least three consecutive `[RED]` tasks write separate files with neither a mark nor an exception line; for `[GREEN]` tasks the file column does not show a dependency, so the gate stays silent there.

**The marking is mutual.** If `T012` carries `⟂ T013`, `T013` must carry `⟂ T012` too; the machine gate takes a one-way marking as an error. A task may list several partners: `⟂ T013, T014`.

**🔴 A `[CHECK]` is never parallel with the task that writes the test or the code it runs.** If the test and its run started together, the `[CHECK]` would run on the old or still missing test file and give a false green. The check is mechanical: if the two tasks share a file, or one runs what the other writes — no `⟂`.

**Example 6 — two independent modules: allowed.** Two different files, neither uses the other:

```
- [ ] T012 [GREEN] Implement the slugify function — `src/textkit/slug.py` ⟂ T013
- [ ] T013 [GREEN] Implement the truncate function — `src/textkit/trunc.py` ⟂ T012
- [ ] T014 [CHECK] Run: `python3 -m unittest tests.test_textkit -k test_slug` — test [TC-01]
- [ ] T015 [CHECK] Run: `python3 -m unittest tests.test_textkit -k test_trunc` — test [TC-02]
```

`T012` and `T013` can be made at the same time; the two `[CHECK]` lines come only after them.

**Example 7 — two tests into two separate files: allowed.**

```
- [ ] T001 [RED] Write the slugify test — `tests/test_slug.py` — test [TC-01] ⟂ T002
- [ ] T002 [RED] Write the truncate test — `tests/test_trunc.py` — test [TC-02] ⟂ T001
```

**Example 8 — the same file: NOT allowed.** Both tasks write `src/textkit/__init__.py`; in parallel they would overwrite each other's change:

```
- [ ] T020 [GREEN] Add the slugify export — `src/textkit/__init__.py`
- [ ] T021 [GREEN] Add the truncate export — `src/textkit/__init__.py`
```

No `⟂` here: `T021` waits for `T020`.

**Example 9 — a test and its own check: NOT allowed.**

```
- [ ] T030 [RED]   Write the empty-input test — `tests/test_slug.py` — test [TC-05]
- [ ] T031 [CHECK] Run: `python3 -m unittest tests.test_slug -k test_empty` — test [TC-05]
```

`T031` runs the test that `T030` writes — if they started together, the `[CHECK]` would run on a test not yet written. No `⟂`.

**Example 10 — a dependency without a shared file: NOT allowed.** Different files, but `T041` calls the new function of `T040`:

```
- [ ] T040 [GREEN] Implement the slugify function — `src/textkit/slug.py`
- [ ] T041 [GREEN] Use slugify in the title generator — `src/blog/title.py`
```

The files differ, yet they are not parallel: `T041` builds on what `T040` creates.

**In short:** the marker is the **kind** of the task (writing a test, writing code, checking, an operation); the box is its **state**. The `[RED]` → `[GREEN]` → `[CHECK]` order makes sure every new behaviour is proven by a test that failed first and passes after.

### Drift files and the `Changes` log

A **content** change to the approved spec and plan (see [The full flow: a mechanical fix or a drift](full-flow.md#a-change-to-the-approved-spec-and-plan-a-mechanical-fix-or-a-drift)) is a numbered drift. The files live in the folder of the cycle, their format is fixed because a machine reads them (`drift-check.py`, `contract-guard.py`, `failure-counter.py`):

| File | When | What it holds |
|---|---|---|
| `spec-drift-NN.md` | if the change touches the spec — this opens the chain | header: `State` (`awaiting approval` → `approved` → `applied`, or `rejected`), `Document`, `Created by`, `Reason category`, `Affected documents` (only in the opening file), `DoD weakening`, `Approved by`; the `Justification` and the `Items` table (`affected identifiers`: `DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, `run-table: <Category>/<Phase>`) |
| `plan-drift-NN.md` | after incorporating the spec drift, or if the spec is not affected, this opens the chain | the same format |
| the `## drift-NN` section of `tasks.md` | after the plan drift | the tasks of the drift, continuing the existing numbering |
| `## Changes` (at the end of `spec.md` / `plan.md`) | at every incorporation | one drift per row: reason category, what changed, who approved it and when, the drift file |

The number is cycle-level, and it identifies one change, not one file (the next free one is given by `drift-check.py --next`; a rejected one is taken too). After the approval the change is incorporated in place in the document: for text and a `DoD` row with a `(drift-NN)` marker, for a table row without a marker (the log and the drift file tie it) — so `run-tests.py`, `dod-check.py` and the gates read the fresh state unchanged. `drift-check.py` tells whether there is a pending drift (then `06`, `07`, `08` and the end of the cycle do not start), and whether the incorporation is complete.

## Question handling (spec-questions.md / plan-questions.md / tasks-questions.md / doc-sync-questions.md)

**The certificate questions are questions of the spec.** If the spec describes an HTTPS connection, and the input does not say where the trusted CA comes from, whether the verification can be turned off (and what its default is), whether there is a hostname check, whether a client certificate is needed, what happens with an expired or unknown certificate, and where the deployed system gets the certificate from — the question goes into `spec-questions.md`; `02` does not guess.

In the spec (02), plan (03) and tasks (04) phases the agent keeps its open questions in a separate file. `tasks-questions.md` primarily serves the fix mode of the 05 self-healing loop (but the normal 04 flow may reference it too). **08-doc-sync** follows the same pattern with `doc-sync-questions.md`: the decision points and the failures of the doc-sync consistency gate go here as `Knn`s, the main agent asks them one by one, and on an open `[ ]` question the phase stops (the subagent — `as-doc-sync-planner` — never asks directly).

**Structure** — the same form in every question register (in the `Open questions` list of the roadmap too); the heading comes from the phase:
```md
# Cycle NN: <title> — Spec/Plan/Tasks/Doc-sync questions

_As an answer the number and the letter are enough; `ok` = the proposal, `all ok` = the proposal for every open question._

- [ ] Q01 — <full question sentence>? — Why it matters: <one sentence>
  - (a) …
  - (b) …
  - proposal: (a), because …
- [x] Q02 — <full question sentence>? — Why it matters: <one sentence> → <decision / short answer>
  - (a) …
  - (b) …
  - proposal: (a), because …
- [ ] Q03 — <full question sentence>? — Why it matters: <one sentence> _(raised by Q02)_
  - (a) …
  - (b) …
  - proposal: (b), because …
```

**The form of a question:** a full interrogative sentence (not a topic label and not a `DoD-NN`), one sentence on what depends on it, two or three options and the agent's proposal with a reason — the question and `Why it matters` in the head line, the options and the proposal below it, one per line. One word is enough as an answer: `ok` accepts the proposal, `all ok` the proposals of every open question, `Q02 b` picks another option; a free-text answer is fine too.

**Rules:**
- **Question round (spec and plan):** the agent puts the open questions in rounds, in order of impact (scope → security → behaviour → technical detail), **at most five** in one round — one message can answer them (`all ok`, or `Q02 b, Q04 ok`). The remaining, low-impact points come as assumptions with a proposed default, for approval; if an answer opens a new, high-impact question, the next round may follow. The questions of the roadmap, the tasks and the doc-sync still come one at a time.
- **Assumptions:** the user approves the `FT-NN` rows of the `Assumptions (to approve)` section of the spec in one question, item by item (`all ok`, or "FT-02 no, 60 s"); on the plan side the small technical defaults come in one `Qnn` question. **Silence is not approval:** a rejected or unanswered assumption becomes a regular question. A machine gate guards this too: while an unapproved (`- [ ] FT`) row stands in the spec, the closing check of `02` (`analyze-gate-check.py --temp-only`) and the spec gate of the later phases stop — the spec cannot get the `Ready for planning` status.
- We **never delete** from the list — a closed question is marked with `[x]`, and the decision is preserved.
- **The answer goes into its place in the document:** the agent replaces the sentence of the spec and the plan that the answer made invalid, it does not write a new one next to it; when a concept is renamed, it marks it once at the first occurrence with "(formerly: X)".
- A new question goes to the end of the list with the next `Knn` number.
- The phase can only be closed if every question is `[x]` and the user has explicitly confirmed it.

**The question flow of the analyze loop (05):** the fixer subagents of the self-healing loop (`spec/plan/tasks-fixer`) also write questions **here** when a real decision is needed — but they **do not ask the user directly**. The question is put by the **orchestrator (05-analyze)**, in the dialogue with a **phase prefix**: `SPEC/K07`, `PLAN/K03`, `TASKS/K02` (in the files the question stays a plain `Knn` — the location of the file encodes the phase). Towards the user, every question gets a phase header: `[PHASE · iter n/max X · PHASE/Knn]`.

**Status transitions:**

| State | Condition |
|---------|----------|
| `Draft` | When the phase is started |
| `Open questions` | There is at least one `[ ]` question |
| `Under PR review` | An external review was requested on the complete spec or the whole plan (`/as-external-review-create`): the cycle is locked until `/as-external-review-process` closes the round (acceptance → the closing status of the phase; rejection → `Draft`) |
| `Ready for planning` / **`Ready for test planning`** / `Ready for tasks` / `Ready for implementation` | Everything `[x]` + the quality check passed + the user confirmed (+ if they asked for an external review on the spec / the whole plan: the review accepted — then the closing status is written by `/as-external-review-process`) |

> **The status chain of `plan.md` has two steps (03a → 03b):** `Ready for planning` (the spec) → **`Ready for test planning`** (`03a` closes the code plan) → `Ready for tasks` (`03b` closes the test plan). `Ready for test planning` is **not** the end of the phase from the cycle's point of view: starting `04` with it is an error, and its entry gate catches it.

**Loop markers.** When a self-healing loop reopens a document for correction, the status takes the phase-appropriate not-done value with a **suffix marker** (e.g. `Draft [analyze-loop]`, `Ready for implementation [validate-loop]`). The meaning of the marker is uniform: **fix mode is active** → the fixer steps the status automatically (without user confirmation; the user only steps in at the questions and at the final PASS), and the marker is at the same time the anchor for resuming after an interruption. At the closing (PASS / a clean review) it comes off; on abandonment (`max X` / 3 attempts / `max 5` / escalation) it stays on the document to signal the stuck state.

| Marker | Loop / reopened document | Fixer | Log |
|---|---|---|---|
| `[analyze-loop]` | 05-analyze / the design docs (`spec`/`plan`/`tasks`) | `spec`/`plan`/`as-tasks-fixer` | `analyze/analyze-report.md` (loop log) + `analyze/iter-NN/analyze-task.md` |
| `[validate-loop]` | 07-validate, `as-validate-quick-flow` / `tasks.md` | `as-implement-fixer` (test, plugin item, DoD) and `as-review-fixer` (`Must fix`; in the PR round the plugin items too) — both 06 fix mode, from the round's `validate-task.md` work list, by the `fixer:` field of the item | `validate/validation-report.md` + `validate/failure-counter.json` |

---

## A uniform `Done` status lifecycle

Every document gets its own phase-specific closing status when it is created (`spec.md` → `Ready for planning`, `plan.md` → `Ready for test planning`, then `Ready for tasks`, `tasks.md` → `Ready for implementation`), and then **moves to `Done` as soon as the validate (07) closes the cycle with a PASS**. This way the 08-doc-sync and the merge branch of the cycle end expect `spec.md`/`plan.md`/`tasks.md` uniformly in the `Done` status. When an external review is requested, the closing status of `spec.md` and of the whole `plan.md` can be written only after the review is accepted (the closing commit measures this — *External review of the spec and the plan*).

> **The status of a document and the state of the CYCLE are two different things.** The three documents stay `Done` after the merge — they really are finished. Whether the **cycle** is done is decided by the cycle end: without a PR the dev test (if the project's `Deploy status` is `ready` and the `End-of-cycle dev test` is `yes`, otherwise the merge), with a PR the PR round and the merge. Until then the roadmap row of the cycle gets no `✅` (on the PR path it gets it after the green result of the merge gate, before the merge, on the cycle's branch), and the generated `cycle-status.md` shows what is left. **After the PASS of the validation** a **"Result"** part stands at the top of `cycle-status.md`: the DoD points with ✓/✗ and the link to the evidence (from the DoD table of `validation-report.md`), the items left open (`not fixing`, pending drift), the `Gate:` line of the spec, after the cycle end the result of the merge, and the three files worth opening (the spec, the validation report, the code review) — on both paths. What comes after the merge (release, production) belongs to the project's CI/CD, outside the framework. So no gate that waits for `Done` is widened item by item.

---
