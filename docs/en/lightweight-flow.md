# Simplified (lightweight) flow

← [Back to the main page](../../README.md) · [Page index](README.md)

The 00–09 diagrams of the [full flow](full-flow.md) describe the **full alespec flow**. This page details the **other route**, the simplified, three-phase flow — for small, well-bounded tasks (configuration, a simpler script, a minor fix from a bug report or from the failure description of a validation — for a new bug, `/as-report-bug` first) that can be solved in 3-4 steps. Its canonical invoking command is `/as-quick-flow`; for choosing between the flows see [Full cycle vs quick flow](routes.md).

Compared with the full flow, here there is **no** separate `plan.md` (the technical outline goes into `spec-plan.md`), **no** `analyze` phase and no full `doc-sync`, and **no** automated self-healing loop in the three phases — the quality gates run inline, updating the hand-written documentation (for example `README.md`) is part of phase 3, and the generated documentation (`docs-generated/`) is updated by the **narrow doc-sync** after the PASS of the validation (see below). After the three phases, however, the **validation is mandatory**: `/as-validate-quick-flow` checks with a self-healing loop (see [The mandatory validation, the inputs and the write boundary](#the-mandatory-validation-the-inputs-and-the-write-boundary) below). The cycle folder of this route carries the marker in its name — `specs/cycle-NN_quick-flow_<cycle-name>/` — so it is visible at a glance which cycles were made on the simplified route. The three-phase route: `spec-plan.md` → `tasks.md` → implementation, with a **mandatory consistency check** and the **deterministic path gate** (`analyze-gate-check.py --paths-only` — the only mandatory gate script of this flow) at the end of every phase, and **⛔ explicit user approval** before every phase transition. The approval does not stay in the conversation: both artifacts get a **`Status` field** (`Draft` → `Ready for tasks`, and `Draft` → `Ready for implementation` → `Ready for validation` → `Done`), and writing the status + the commit is a single, uninterruptible step pair — this is what lets the cycle survive a `/clear` or an interruption. The git convention (main branch, branch naming, No-VCS, commit format) comes from the `Git and branching conventions` section of `conventions.md`, it is not hardwired in the skill.

**If the task is even smaller than this:** for a very small change that leaves behavior untouched (a POC, a quick intervention, e.g. a config map) there is the small-change path, `/as-small-change` — without a cycle, a spec-plan and a validation, with one approval, the fast tests and static checks. A crutch, not a quality route: for production code this quick-flow remains. On an overrun of its size guard or on a behavior change the small-change path sends here exactly (`/as-quick-flow input: <the description>`). See: [Full cycle vs quick flow](routes.md).

**How does a cycle start?** The user hands over a task, the agent looks at the working tree with one call (`git-preflight.py --json`: dirty tree, fresh main branch, the branch of another cycle), at the running cycles with another (`cycle-open.py --next --flow quick-flow --json`): next to a running, active cycle the quick-flow does not open a new cycle, because one cycle implements at a time and the quick-flow implements in a single run — the script stops and gives two routes: if the task is a bug, `/as-report-bug`, if it is a new task, the quick-flow after closing the running cycle (the continuation of the own quick-flow cycle, the bugfix quick-flow too, is not stopped). Then it clarifies the goal with a short **interview (grill)** — it keeps asking until it has all the information for `spec-plan.md`: at most five questions per round, each with options and a proposal (`ok` = the proposal, `all ok` = all of them), and it writes the small points with a proposed default under the `Assumptions (to approve)` part of `spec-plan.md`, asking for their approval in one question, item by item (an assumption not approved stays an open question). The **flow-size decision is made on the basis of this interview**: the agent continuously weighs whether the task really fits into the simplified flow (3-4 steps, a single component, no complex up-front design). If the task outgrows this (more code to write, several components, integration, complex design), the agent **stops even before `spec-plan.md`** and proposes the full alespec process (`01-add-cycles`). Only if the task really is small does it propose a name, ask for approval, and the cycle number, the folder and the branch are given by `cycle-open.py` (`--next`, then `--create <name> --flow quick-flow`; the branch name by the template of `conventions.md`, with a `<jira>` placeholder it also asks for the ticket number). The roadmap row of the cycle goes before the planned items not started yet, and the numbers of the planned items move back by one — `cycle-open.py` does this too, and the closing message says so. The three commits (closing phases 1 and 2, the closing commit of the implementation) are one `phase-commit.py` call each, with the commit format of `conventions.md` (`--message`). **A return to an existing cycle** (after an interruption or a `/clear`, "let's go on"): the working-tree call runs only for a new cycle; on a return the entry of the phase prints in a `RESUME:` line where the cycle stands (from the status of `spec-plan.md` and `tasks.md`), and the agent continues from it, not from the text of the request — it does not put an already closed phase (for example the approved tasks) up for approval again, it asks. As long as phase 3 has not started, the entry stops on a modified or new file outside the folder of the cycle, and asks file by file: your work (commit it outside the cycle, or set it aside), your file that has to stay (`--keep <file>`), or the agent's (a restore) — code cannot slip in unnoticed during planning.

## Flowchart

```mermaid
flowchart TD
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef decision fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;

    Start(["The user hands over a task"]):::userInput
    Git["① Preparing the git branch<br/>(feature branch, clean working tree)"]:::design
    Interview["② Giving the goal + interview (grill)<br/>≤ 5 questions with a proposal per round ·<br/>assumptions in one approval"]:::design
    SizeCheck{"Is the task really small?<br/>(3-4 steps · one component ·<br/>no complex design)"}:::decision
    Redirect(["It outgrows this → redirect<br/>to the full flow (01-add-cycles)"]):::userInput
    NameApprove["③ Cycle number + name proposal<br/>→ ⛔ user approval"]:::design
    Dir["④ Creating the cycle folder<br/>(specs/cycle-NN_quick-flow_...)"]:::design

    P1["<b>Phase 1 — Specification (spec-plan.md)</b><br/>goal, parameters, technical outline (plan substitute),<br/>test strategy WITH A TARGET ENVIRONMENT, README plan"]:::design
    C1["Consistency check + path gate<br/>(paths, names, ports match)"]:::doc
    Stop1{"⛔ User<br/>approval?"}:::userInput

    P2["<b>Phase 2 — Task list (tasks.md)</b><br/>tickable steps with a [local]/[remote] label,<br/>the test before the documentation, a logical test order"]:::design
    C2["Consistency check + path gate<br/>(tasks.md ↔ spec-plan.md)"]:::doc
    Stop2{"⛔ User<br/>approval?"}:::userInput

    P3["<b>Phase 3 — Implementation</b><br/>code per tasks.md in ONE pass,<br/>real-time ticking, leftover sweep"]:::dev
    Test{"Are the tests green?"}:::decision
    Stuck{"Stuck?<br/>(2-3 rounds, same defect)"}:::decision
    Ask(["Stop → a targeted,<br/>forward-moving question to the user"]):::userInput
    Close(["Closing: tasks.md → Ready for validation, documentation updated,<br/>closing commit + roadmap note"]):::start
    Val["<b>/as-validate-quick-flow</b> — mandatory, with a fix loop<br/>(PASS → tasks.md = Done)"]:::dev
    Done(["Done"]):::start

    Start --> Git --> Interview --> SizeCheck
    SizeCheck -- "No (it outgrows this)" --> Redirect
    SizeCheck -- "Yes" --> NameApprove --> Dir --> P1
    P1 --> C1 --> Stop1
    Stop1 -- "No → waiting" --> Stop1
    Stop1 -- "Yes → status: Ready for tasks + commit" --> P2
    P2 --> C2 --> Stop2
    Stop2 -- "No → waiting" --> Stop2
    Stop2 -- "Yes → status: Ready for implementation + commit" --> P3
    P3 --> Test
    Test -- "No (it fails) → fix, then THE SAME<br/>step again, with its selector" --> Stuck
    Stuck -- "No" --> P3
    Stuck -- "Yes" --> Ask
    Ask --> P3
    Test -- "Yes" --> Close --> Val
    Val -- "PASS" --> Done
    Val -. "stops → failed-validation-NN.md<br/>(an open input for /as-quick-flow)" .-> P1
    P3 -. "spec defect → back to phase 1<br/>+ re-approval" .-> P1
```

## The three phases in brief

| Phase | Output | Main rule | Gate at the end of the phase |
|---|---|---|---|
| **1. Specification** | `spec-plan.md` (`Draft`) | Goal + parameters + a **technical outline** (the scaffolding that substitutes for `plan.md`: affected files — in a layered project with the affected layer, by the `## Architecture` section of `conventions.md` —, key elements, execution order, main error branch — if a cleanup / release can fail after a successful step, its end result too) + test strategy + README plan. The six mandatory elements of the test strategy: a **`Target environment` field**, for a non-local target a **literal target host + a reachability probe + a `localhost` ban**, a **`[local]`/`[remote]` label**, a **"what it verifies and why" assertion** (with a calibration sample), a **vacuous-test ban**, and **`skipped` is not evidence**. If there is an open item in the `spec-input-from-prev.md` of the cycle folder or in the `spec-input-for-upcoming.md` of the previous cycle, it **asks about each item**: implement it in this cycle (into `spec-plan.md`, in the source `→ incorporated`), or copy it on into its own `spec-input-for-upcoming.md` (`→ handed on`, with a new roadmap pointer) — except an item whose pointer stands open in the entry of an already taken-up cycle: it belongs to that cycle and stays open; its own detailed items meant for the next cycle go there too. It modifies **no** project file here; for a change of `conventions.md` that affects the project convention it gives the `/as-project-setup <section> <the request in one sentence>` command to copy (as part of the cycle the outline records it, phase 3 carries it out). | Consistency check + the **path gate** → **⛔ explicit approval** → status `Ready for tasks` + commit |
| **2. Task list** | `tasks.md` (`Draft`) | Tickable steps built on the technical outline; on entry, a **status gate** on `spec-plan.md`. Testing comes **before** the documentation update, in a logical **test order** (create the resource first, only then check it); every test step carries the `[local]`/`[remote]` label, the assertion, the probe and the **selector-scoped** command. The regression run is a separate, **last** step. | Consistency check (against `spec-plan.md` too) + the **path gate** → **⛔ explicit approval** → status `Ready for implementation` + commit |
| **3. Implementation** | code + updated documentation | Exclusively per `tasks.md`, **in a single pass** (ticking off a task is not the end of a phase), with real-time ticking. After a replacement/rename, a **leftover sweep** (`grep` for the old form). **One run = one identifiable test:** a failing test → fix + **the same step** again with its selector; a collective run does not replace the per-step ones. | Tests green (the skipped ones stated) + the quick checks (the `command` instances of the `implement_check` anchor; it fixes a failure itself, at most 3 attempts) + documentation done + `docs-generated/` drift note + agreed → `tasks.md` = `Ready for validation` + **closing commit per `conventions.md`** — `Done` is written by the PASS of the mandatory validation; the tail of the closing message (commit → link → `/clear` → `/as-validate-quick-flow`) comes from `phase-close.py`, and the closing message of the validation also gives only the command matching `PR submission` |

## Two built-in loop breakers
- **Stuck detection (phase 3):** if the same defect still fails after 2-3 fixing rounds, or the solution goes round in circles, the agent **stops**, summarises what it tried + the exact error message + its hypotheses, and asks a **targeted question broken down to a decision or a piece of data** — it does not keep trying blindly.
- **Phase rollback on a spec defect:** if it turns out during the implementation that `spec-plan.md` is incomplete or wrong, **deviating from it silently is forbidden** — back to phase 1, update `spec-plan.md` (and `tasks.md` if needed), then **re-approval**, and only then onwards.

## The agents (read-only diagnosticians; the `as-researcher` and the `as-analyzer` are optional)

The simplified flow deliberately uses **few** specialists. The `as-researcher` and the `as-analyzer` are **optional** — for a small task the main agent does the work without a subagent too, and with a weaker/cheaper model they can be safely skipped. The `as-reviewer` runs in the mandatory validation (`/as-validate-quick-flow`).

| Agent | Phase | What it gives | When it is worth it |
|---|---|---|---|
| [`as-researcher`](../../prompts/agents-hu/as-researcher.md) | 1 (spec-plan.md) | Affected source files (`path:line–line`) + a list of documents to update | When modifying an existing codebase, if the set of affected files is not obvious |
| [`as-analyzer`](../../prompts/agents-hu/as-analyzer.md) | 2 (tasks.md) | `spec-plan.md` ↔ `tasks.md` consistency diagnosis (coverage gap, under-specification); the items are `Must fix` / `Suggested` / `Nice to have` | For a task list with several requirements that easily slips |
| [`as-reviewer`](../../prompts/agents-hu/as-reviewer.md) | validation (`/as-validate-quick-flow`) | Code review of the diff of the round → `Must fix` / `Suggested` / `Nice to have` (`MF-NN` / `SG-NN` / `NH-NN`) | Mandatory: it runs in every round of the validation |

> **Contract substitutions (given by the skill; the body of the agent prompts is unchanged):** the `as-analyzer` gets **no scope parameter** (it carries all five categories) and runs without a slice file, and its input is the `spec-plan.md` + `tasks.md` **pair** — its input point referencing `plan.md` is empty. The `as-reviewer` gets the **technical outline** of `spec-plan.md` instead of the mandatory `plan.md`, and writes into `specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/round-NN/code-review.md` (the round folder of the validation; in the PR round `pr-validate/`); the `MF-NN` / `SG-NN` / `NH-NN` identifiers and the incremental writing are kept. The self-healing loop is driven by the validation skill, not by the agent.

> **What this flow does NOT use:** the `as-spec-fixer`, `as-plan-fixer` and `as-tasks-fixer` wrappers, the `as-test-reviewer` and the `as-doc-sync-planner` — these are the entry points of the analyze loop, of the full flow's validation with its DoD gate, and of the `docs-generated/` sync. The `as-implement-fixer` and the `as-review-fixer`, however, work in the fix loop of the validation. In phases 1–3 there is no automated loop (defects are fixed inline by the main agent), and there is no separate generated doc layer (the documentation is part of phase 3). If these genuinely became warranted, that is the sign that **you have to switch to the full alespec flow**.

## Starter prompt (copy-paste)

```
/as-quick-flow input: <a short description of the task>
```

Taken over from a brainstorm (`NN` is the number of the `.as-brainstorm/` working file):

```
/as-quick-flow brainstorm: NN
```

If the working file describes a bug of an existing behaviour, the quick-flow stops and recommends `/as-report-bug brainstorm: NN`: the bug starts on the bugfix route, from the bug report.

## Example prompt

Walking through a small task. There is **a single starting prompt** here; after that the flow is **conversational** — the phase transitions are driven by your short, natural-language approvals at the ⛔ gates (there are no separate phase prompts as in the full flow). In the block below, the quoted lines are your answers:

```
# ①  Start — handing over the task
/as-quick-flow input: Add a `/health` endpoint to the acme-login app that returns 200 OK with a "status: ok" JSON.

# ②  Interview + size + name  (the agent leads; you answer)
   → preparing the git branch + the grill interview (at most five questions with a proposal, the assumptions in one itemised approval; you: "all ok") → since the task is small, it proposes: cycle-03_quick-flow_add-health-check
   you: "ok, go with that name"

# ③  ⛔ Phase 1 — approving spec-plan.md
   → it stops after spec-plan.md + the consistency check + the path gate
   you: "I approve the spec, tasks.md can come"

# ④  ⛔ Phase 2 — approving tasks.md
   → it stops after tasks.md (status: Ready for implementation + commit)
   you: "fine, you can start the implementation"
   → (in a training installation the whole cycle is one run: phases 1 and 2 do not stop for approval — the model decides, one commit for both documents —, then phase 3 and the validation follow in the same session, without `/clear`; the closing message with the table of the decisions comes once, at the end)

# ⑤  Phase 3 — implementation
   → it implements per tasks.md in ONE pass, selector-scoped tests, documentation → tasks.md = Ready for validation + closing commit

# ⑥  Mandatory validation
/as-validate-quick-flow input: @specs/cycle-03_quick-flow_add-health-check
   → tests + static checks + code review, with a fix loop → PASS → tasks.md = Done
   → (in a training installation: inside the `/as-quick-flow` run, one round without a fix — the `command` plugins only, your agent's own short review instead of `as-reviewer` —, open items go by a training acceptance; called by itself the same — on an unfixable stop one question: closing with a training acceptance)
```

> If it turns out during the interview (②) that the task is bigger after all, the agent stops here and proposes the full flow (`01-add-cycles`) — see the "it outgrows this" branch of the [flowchart](#flowchart). The decision to switch flows is yours.

## The mandatory validation, the inputs and the write boundary

**In a training installation** (`--training-mode`) the quick flow is **one run**: in phases 1 and 2 the model decides instead of asking, the two documents close with one commit, and phase 3 and the mandatory validation follow in the same session; the validation is **one round without a fix** — the tests, only the `command` plugins of `implement_check` and `validate_scan` (an `mcp` / `agent` instance is `SKIPPED`), the agent's own short review instead of `as-reviewer` —, and it goes on with the open items (training acceptance). The bug-fix quick flow runs the same way — see [Training mode](installation.md#training-mode---training-mode).

**HTTPS in the quick-flow.** For an HTTPS connection phase 1 names the source of the trusted CA, and plans a negative test (an unknown CA → the connection is refused). With `HTTPS everywhere: yes` the entry of the validation **warns** about the `http://` addresses of `spec-plan.md` (`analyze-gate-check.py --http-only`, with the `HTTP exceptions` list) — there is no gate, the `TLS connections` table and its gate checks belong to the full flow; the review treats a plain HTTP mock as `Must fix` here too, and `local-tls.py` can be used here too.

**A quick-flow cycle that affects the deployment.** Whether the cycle affects the deployment, `spec-plan.md` does not state — it is a machine fact: `run-tests.py --deploy-affected <cycle>` decides it (when phase 1 closes and at the entry of `/as-validate-quick-flow`), from the diff of the cycle (since the main branch) and the file references of `spec-plan.md`, by the `files` rows of the `## Deploy-affecting changes` table of `conventions.md` (the `config` conditions do not count here: the quick-flow has no configuration lifecycle table). **If it does, the quick-flow asks when phase 1 closes whether the validation should try out the deployment** (what changes, what would run, recommending `yes`), and writes the answer into `spec-plan.md`: `Deploy trial during validation: yes | no — <reason>`; **a missing field counts as `yes`**. With `yes` the full round runs a **trial deploy** with the project hook after the heavy tests — the same step as in the full flow —, and, if the project asks for it (`Dev deploy during validation: yes`), it then **also deploys onto the shared dev environment**, and runs the dev test with the `dev-test` rows of the project table (with one confirmation at the start of the run; [when the validation deploys](conventions.md#deploy-affecting-changes-when-the-validation-deploys)); without a trial target `package-smoke` protects, and whether the configuration of the smoke is deployment-like is checked by the review (the quick-flow has no configuration lifecycle table for the gate to compare it with). With `no` the trial deploy, the `package-smoke` row and the dev deploy are skipped on the developer's machine, the step table states it with the plan's decision; the PR round still runs a trial deploy in CI. The fix loop of the PR-less end of the cycle (`round-folder: dev-test`) and the PR round run the same way here.

**A build not built yet.** If a row of `conventions.md` is `planned — <command>` (the build or a part of it does not exist yet), the entry of `/as-quick-flow` does not start: a full cycle builds the build first (`/as-add-cycles`, `The cycle builds the build system: yes` in the plan's header).

**A support-code cycle in quick-flow.** If the cycle changed only test support code (by the `## Test support code` table of `conventions.md`), the entry of `/as-validate-quick-flow` writes a `PRODUCT-CHANGE: no` line, and if the `Validation categories` include a `gyors` one (`QUICK-CATEGORY: yes`), the validation closes with a support-code round: only the quick categories run, a green round is a PASS; with `Validation categories: none` or without a quick category the full round runs. The end of the cycle then does not bump the version ([Conventions](conventions.md#test-support-code-what-is-not-the-product)).

**The validation is mandatory.** After the closing commit of phase 3 the status of `tasks.md` is `Ready for validation`, and the cycle is validated by **`/as-validate-quick-flow`** — with the same round and fix loop as `/as-validate` of the full flow (at most three fix attempts, `as-implement-fixer` / `as-review-fixer`), but without the DoD gate and the test review. The green full round (PASS) writes the `Done` status into `tasks.md`. The same skill runs in the PR round too (`pr-validate/`). In a project with PRs `/as-create-pr` comes after the validation, without `08`: the gate of opening the PR (`validate-gate-check.py --pr-ready`) looks in the quick-flow at the trace of the narrow doc-sync (the gate of the generated documentation with the cycle's marker), and at whether code has changed since the green validation round — it asks for no `doc-sync-plan.md`. If the loop stops, a `failed-validation-NN.md` failure description is written, and it comes back to `/as-quick-flow` as an open input.

| | `/as-validate` (full flow) | `/as-validate-quick-flow` |
|---|---|---|
| Plan | `spec.md`, `plan.md`, `tasks.md` | `spec-plan.md`, `tasks.md` |
| Tests | from the machine-readable run table of `plan.md` | from the project-level table of `conventions.md`, filtered to the `Validation categories` field of `spec-plan.md` |
| The lint of the table before the round | `run-tests.py <plan.md> --lint` — with a `ready` deploy, the entry stops without a `package-smoke` row or a stated exception (not with the `no` decision of a cycle that affects the deployment) | `run-tests.py --table-source conventions --lint` — the validation fixes a faulty cell in `conventions.md` (only the command stays); the `package-smoke` row is inherited from the project-level table, and its absence stops the same way — not with the `no` decision of a cycle that affects the deployment |
| Static checks and code review | yes | yes |
| DoD gate · `as-test-reviewer` | yes | no |
| Fix loop | at most three fix attempts | the same |
| After PASS | `spec.md`, `plan.md` and `tasks.md` become `Done` | `tasks.md` becomes `Done` |
| An error of the plan | a mechanical fix or a drift (with approval) | **no drift:** the validation fixes `spec-plan.md` directly; a silent weakening of the tests (dropping a category, skipping a test) is flagged by `contract-guard.py`, and a deliberate weakening needs one sentence from the user |
| On a stop | `failed-validation-NN.md` | the same |

**The affected inventory tests and the cycle's own tests.** At the end of `spec-plan.md` a mandatory `## Affected inventory tests` section stands too: the cycle picks the affected **existing** tests from the project's test inventory (`docs-generated/test-inventory/`) (`| TI | Test file | Why affected |`), or `none` + a reason. The category of every picked item has to be among the `Validation categories` — so the validation runs it, and its result is linked to its Testmo inventory case; the entry gate of the validation measures it (the section, the existence of each `TI-…`, its live state, its category). The quick-flow adds **nothing** to the inventory — no new item, no change, the bugfix quick-flow neither; a reproducing test is not mandatory here. The cycle's new tests stay its **own tests**: the narrow doc-sync collects them from the cycle's diff into the cycle folder's `quick-flow-tests.md`, the inventory gate (and the `08` of a later full cycle) does not require them and does not take them in, and in Testmo they become the cases of the `cycles/<cycle folder>/automated` folder (see: [Testmo](plugins.md#testmo)).

**The narrow doc-sync.** The quick-flow does not defer the generated documentation (`docs-generated/`) either: the PASS path of `/as-validate-quick-flow` — only in the `validate` round folder — updates it before the closing commit. It is the fast version of the full `08-doc-sync`: without the planner subagent, a `doc-sync-plan.md` and a bootstrap, with the `08`'s mechanical affectedness rule (only the affected sections of the files the diff affects, the header's coverage marker raised to the cycle's id), `design-drift.md`, the folder index, the list of the cycle's own tests, **one** question about `test-conventions.md` (instead of the item-by-item promotion questions), the gates (`ds22-gate-check.py`, `test-inventory-check.py`) and the `after_doc_sync` anchor (for example the Confluence publication).

**The first cycle is always a full one.** The project's first cycle cannot be a quick-flow, nor a bugfix cycle: the generated documentation and the test inventory are made by the `08` of the first full cycle, the quick-flow only updates them. `cycle-open.py` enforces it: as long as there is no `docs-generated/system-overview.md`, the quick-flow and the `--bugfix` opening stop (`exit 2`), and recommend `/as-add-cycles`.

**The two category fields.** At the end of `spec-plan.md` there is one line with two fields: **`Validation categories`** (the validation runs these) and **`Dev-test categories`** (only if `conventions.md` prescribes a deploy section; otherwise the field is omitted; it may only name non-local categories — running against the deployed instance: the cycle end stops a local one before the run). *How it runs* stays in the table of `conventions.md`, here you only select; it cannot be left empty — if there is nothing to run, it holds `none` and half a sentence of reason. **Without a PR** the quick-flow cycle also closes with `/as-merge-deploy-test`: with a `ready` deploy and `End-of-cycle dev test: yes` deploy to the test environment and dev test from the second field (with `no` it merges after the local validation); with `none` the health check is the evidence. On a failure, here too the `Failure diagnostics` runs first (`diagnostics.log`), then the rollback, and the skill flags the first run of the deploy chain. If the `Dev-test categories` field is added at the end of the cycle (an old cycle), `spec-plan.md` changes without a drift, but `contract-guard.py` prints the change, and the line goes into the dev test report (`dev-test-report.md`).

**The plugin anchors on the lightweight paths.** Of the phases' anchors, quick-flow runs only `implement_check` (in phase 3, the quick checks), and in the validation the validation anchors (`before_validate`, `validate_scan`, `after_validate`), and after the PASS the `after_doc_sync` anchor of the narrow doc-sync; the other anchors — those of the planning phases, the other anchors of the full doc-sync and the cycle end — run only on the full path. The small-change path (`/as-small-change`) also runs only `implement_check`, strictly: there a check that did not even start (`FAIL_FATAL`) stops too, since no validation follows. Neither lightweight path runs a source anchor (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`), nor writes a `cycle-sources.md`; an `on_fatal: ask` instance on `validate_scan`, however, asks in the quick-flow validation too (retry · continue without it · stop), as on the full path. Of the four anchors of a `jira` transition instance, quick-flow runs only `before_validate`, and without a `cycle-sources.md` it is `SKIPPED` (the issues do not move); the small-change path runs none of them ([Plugins — `jira`](plugins.md#jira)). The anchors: [Plugins — the anchor reference](plugins.md#point-reference).

**Inputs.** `/as-quick-flow` also accepts an open input: `input: @…/failed-validation-NN.md`, or a `Recorded` bug ticket (`bugfix-XX/`) / `Open` failure description standing in the cycle. It is an input in a closed cycle too: the document where the defect belongs is reopened (`Draft`; for a code defect the fix becomes a new task), and after the usual approval the status of the input becomes `Incorporated`. For a reopened cycle the `RESUME:` line of the entry shows this too (a closed cycle with an open input → phase 1).

**Write boundary.** Phases 1 and 2 **write nothing outside the cycle folder** (to the roadmap only the cycle's own entry), even if the user asks for a file to be changed: the request goes into `spec-plan.md`, and carrying it out is the implementation's job. The phase-closing call (`phase-commit.py`) checks the boundary before the commit: on a file outside it, it stops without a commit and asks file by file (`--keep` or a restore). Exception: closing an existing item in the `spec-input-for-upcoming.md` of another cycle (after the question of phase 1). **A machine guards the phase boundary, too:** the commit of phase 1 (`phase-commit.py --phase quick-flow-1`) stops if a `tasks.md` was born in the folder of the cycle before the first approval of `spec-plan.md` (a step back from phase 2 or 3 passes).
