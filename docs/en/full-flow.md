# The full alespec flow (00–09)

← [Back to the main page](../../README.md) · [Page index](README.md)

This chapter describes the **full, many-phase** development route with its flowcharts — from the project setup (00–01) through the per-cycle loop (02–09) to the merge, including the self-healing loops. The **other route**, the simplified three-phase flow, is detailed on the [Simplified (lightweight) flow](lightweight-flow.md) page.
## High-level summary

This diagram summarises the sequential process of phases 00–09, the entry points, the interview loops and the defect-fixing feedback paths.

```mermaid
flowchart TD
    %% Styling definitions
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    %% Entry points
    Start1(["Start in an empty project"]):::start
    Start2(["Add a new cycle"]):::start
    BS(["<b>/as-brainstorm</b> (optional)<br/>exploratory ideation before the spec<br/>.as-brainstorm/brainstorm-NN.md"]):::userInput

    %% Phase boxes
    0["<b>0. Project Setup</b><br/>(create conventions.md)"]:::setup
    1["<b>1. Init Cycles</b><br/>(create roadmap.md, cycle dir)"]:::setup
    2["<b>2. Create Spec</b><br/>(create spec.md)"]:::design
    3["<b>3. Create Plan</b><br/>(two steps: 03a code plan + 03b test plan → plan.md)"]:::design
    4["<b>4. Create Tasks</b><br/>(create tasks.md from plan.md)"]:::design
    5["<b>5. Analyze</b><br/>(cross-phase consistency check)"]:::design
    6["<b>6. Implement</b><br/>(create code from plan.md and tasks.md)"]:::dev
    7["<b>7. Validate</b><br/>(regression, plugins and E2E check)"]:::dev
    8["<b>8. Doc-sync</b><br/>(docs-generated/ consistency + objective gate)"]:::doc
    9["<b>9. Merge and Deploy Test</b><br/>(no PR — deploy + dev-test, then merge)"]:::review
    9a["<b>9a. Create PR</b><br/>(PR submission: yes)"]:::review
    9b["<b>9b. Merge</b><br/>(validation in pr-validate/, then merge)"]:::review
    DEV["<b>Dev deploy + dev-test</b><br/>(PR path: project CI/CD — outside the framework)"]:::out
    End([Cycle finished]):::start

    %% Clarifying interview nodes
    Int0(["At most 6 core questions<br/>+ one approval of the proposed-values table"]):::userInput
    Int1(["User interviews"]):::userInput
    Int2(["User interviews"]):::userInput
    Int3(["User interview"]):::userInput
    RV(["External review — PR / MR on the spec or the whole plan (optional)"]):::review

    %% Starting connections
    Start1 --> 0
    Start2 --> 1

    %% Optional antechamber: the brainstorm is not a phase — it feeds phase 00/01
    %% through the cycle-design-input.md distilled from the working file (BS18).
    BS -. "no conventions.md yet" .-> 0
    BS -. "brainstorm: NN → cycle-design-input.md" .-> 1

    %% Transitions and feedback paths between the phases
    0 --> 1
    0 <--> Int0

    1 --> 2
    1 <--> Int1

    2 --> 3
    2 <--> Int2

    3 --> 4
    3 <--> Int3
    2 -.-> RV
    3 -.-> RV

    4 --> 5

    %% The analyze self-healing loop (05):
    %% on FAIL the orchestrator starts the fix mode of the earliest affected phase
    %% (02/03/04) (fixer subagents), then re-derivation along the existing 2→3→4→5
    %% forward path (02→03→04) → re-analyze, up to max X=3.
    5 -. "FAIL → as-spec-fixer (02 fix mode)" .-> 2
    5 -. "FAIL → as-plan-fixer (03 fix mode)" .-> 3
    5 -. "FAIL → as-tasks-fixer (04 fix mode)" .-> 4
    5 <--> Int5(["User interview<br/>(open question of a fixer → answer → continue)"]):::userInput
    5 -- "max X reached without PASS → stops + asks" --> StopAnalyze(["Loop abandoned — human decision"]):::userInput
    5 -- "PASS" --> 6

    6 --> 7

    %% The validate self-healing loop (07) — tests AND code review in one loop (RV1):
    %% on FAIL the orchestrator (07) starts the as-implement-fixer or the as-review-fixer
    %% subagent (06 fix mode) → re-validation until PASS — with three stopping
    %% limits; an error of the approved spec/plan is a mechanical fix or a drift (VD3b).
    7 -. "FAIL (test/plugin item/DoD or Must Fix)<br/>→ as-implement-fixer / as-review-fixer → re-validate" .-> 6
    %% A classification BEFORE the stop (VD3b): is an open Must fix a content error — the
    %% [spec-conflict: DoD-NN] marking of the review and the fixer's escalation come here too.
    %% Content → a drift (even after the three attempts); only if none, the stop.
    7 <--> Int7(["User interview<br/>(approving a drift · a failure description at a stop)"]):::userInput
    7 -- "a content gap in the spec / plan, or the correct fix<br/>clashes with a DoD-NN ([spec-conflict]) → drift-NN" --> StopValidateEsc(["Approving the drift (user)<br/>→ incorporation → as-implement-fixer → a new full round"]):::userInput
    7 -- "no content item, and the limit exhausted without PASS → stops<br/>(at the drift limit: the spec question is the user's decision)" --> StopValidate(["Loop stops — human decision"]):::userInput
    7 -- "PASS" --> 8

    %% Doc-sync (08): plan (as-doc-sync-planner) → mechanical execution → objective gate (DS22).
    %% NOT a self-healing subagent loop; on a gate failure, human-driven correction (doc-sync-questions.md).
    8 <--> Int8d(["User interview<br/>(gate failure / decision point → doc-sync-questions.md)"]):::userInput
    %% The TWO BRANCHES of the cycle end — the `## Review and merge` section of
    %% `conventions.md` decides which one runs (the PRESENCE OF A PR, not the mode).
    8 -- "isolated SDD (no PR)" --> 9
    8 -- "centralized SDD (PR required)" --> 9a

    %% PR-less branch (09): after the main-branch check (pr-round.py fresh) and the version
    %% bump — if the deploy status is ready and the end-of-cycle dev test is yes — deploy and dev-test,
    %% then a MANUALLY confirmed merge (RD8). There is no pre-merge test round: the local 07
    %% is the quality gate. If the main branch moved, or code changed since 08: synchronise,
    %% re-validate, doc-sync.
    9 -. "the main branch moved / code changed since 08<br/>→ synchronise + 07 + 08" .-> 7
    9 -- "deploy + dev-test green → merge (manual confirmation)" --> End
    9 -. "dev test fails → diagnostics → self-healing loop (a dev deploy in its rounds) → green: merge" .-> 9
    9 -. "the loop stops → rollback → failed-validation-NN.md (dev-test/)" .-> FV

    %% PR branch: the PR triggers the CI/CD. 9b runs the same validation into the
    %% pr-validate/ folder as the local 07 (with the fix loop), and merges only when green.
    9a --> 9b
    9b -. "code changed → 08-doc-sync again" .-> 8
    9b -. "stops / waits for a human → failed-validation-NN.md (pr-validate/)" .-> FV
    9b --> End
    End -. "after the merge (PR branch only)" .-> DEV
    FV(["failed-validation-NN.md<br/>06 (code) · a spec-level decision → a drift<br/>the proposed phase restarts"]):::userInput
```

## Test points — where we test, and what it proves

In the `as` SDD, testing starts on the **developer's machine** and continues on one of two paths — depending on whether the `## Review and merge` section of `conventions.md` says there is a PR (`PR submission`). The points are not redundancy: each one proves something **different**, and none can replace another. The tests run from the machine-readable run table of `plan.md`; the structure of this table and of the two coverage tables is described in the "The tables of `plan.md`" section of [The artifact files of a cycle](cycle-artifacts.md#the-tables-of-planmd).

1. **`validate` (07) — the quality gate**, on the developer's **local machine**, on the cycle branch. The start of the validation (the `before_validate` anchor) → fast tests → static layer (the plugin instances of the `validate_scan` anchor — Sonar by default, `01-sonar-local`; next to it for example a linter or a security scanner, [Plugins](plugins.md) —, and the code review) → heavy tests → DoD gate → at the end, once on every exit, the `after_validate` anchor and the teardowns. At the end of a green full round the **`as-test-reviewer`** agent compares the tests with `test-conventions.md`, the spec and the plan. A failure starts a self-healing loop (at most three fix attempts). If the `Deploy status` of `conventions.md` is `ready`, the run table also needs a **`package-smoke`** row (with the `no` trial decision of a cycle that affects the deployment it does not run on the developer's machine): it starts the built package with the configuration of the deployment template, waits for the health check, then stops it — or a stated exception in the deploy section (`**package-smoke:** none — <who, when, why>`); without either, the entry of the validation stops. **If the cycle affects the deployment, and its plan decides `yes` on the trial**, the full round also runs a **trial deploy** after the heavy tests: the project's hook (`.alespec-hooks/sandbox.sh`) deploys the code of the cycle into a trial target (the `sandbox` or the `local-cluster` mode) and smoke-tests it — it does not touch the shared development environment —, and its failure goes into the fix loop. There is a trial target only when the `Trial deploy status` is `ready`; with every other status `package-smoke` protects with a deployment-like configuration, and with `needed` / `planned` the validation states the skip, with the command to fill it in (`/as-project-setup deploy`) ([the trial deploy and the hook](conventions.md#the-trial-deploy-and-alespec-hookssandboxsh)). **If the project asks for it** (in the `## Deploy-affecting changes` section of `conventions.md` `Dev deploy during validation: yes`, the `Dev deploy route` fits the path of the project, and the `Deploy status` is `ready`), the full round of a cycle that affects the deployment, after the trial deploy, **also deploys the code of the cycle onto the shared dev environment** (with the cycle tag), waits for the health check, and runs the `dev-test` rows: so a deployment error already shows in the fix loop of the validation. One confirmation is needed at the start of the run, in the rounds of the loop the step deploys again without a question; the rollback command runs only when the loop stops ([when the validation deploys](conventions.md#deploy-affecting-changes-when-the-validation-deploys)).
2. **PR-less branch: deploy + dev test (`as-merge-deploy-test`, 09).** The skill does not bring in the main branch, it measures it (`pr-round.py fresh`): if it has not moved — the last green full round of the validation stands on today's tip of the main branch, and no code changed since — it goes on without re-testing; if it moved, it stops and gives what to do: `/as-synchronize`, `/as-validate`, `/as-doc-sync`, then `09` again. After the check and the version bump — if the `Deploy status` of `conventions.md` is `ready` and the `End-of-cycle dev test` is `yes` — the skill deploys to the test environment after a confirmation, waits for the health check, and runs the dev test (`test-report/dev-test/`, its report is `dev-test-report.md`); only a green result leads to the merge — with a single exception: after an environment error the user may skip the dev test with a reason, and the cycle is merged after the "without a dev test" merge confirmation. **There is no pre-merge test round:** the local `07` is the quality gate, and the PR-less branch is meant for a one-developer project without parallel merges. The deploy runs **before** the merge, so a failed dev test stops before the merge and the `main` stays untouched. On a failure the `Failure diagnostics` command saves the cause (`dev-test/diagnostics.log`), and **the fix loop starts without human intervention** — on the pattern of the PR round the validating skill runs into the `test-report/dev-test/` folder (the first round from the dev test failure, with fixing agents, a shared counter; the full round, after the tests, the plugins of the `validate_scan` anchor and the code review, runs the trial deploy, then deploys onto the dev environment with the bumped version and runs the health check and the dev test); after the green loop there is no further question and no further deploy: the report gate and the merge come. The rollback command runs only when the loop stops ([the dev-test loop of the cycle end](self-healing-loops.md#dev-test-loop)). A manual way back (failure description → `06` → `07` → `08` → `09`) comes only after the loop ran out, a non-fixable case or an environment error. If the deploy chain has never run successfully (no `DEPLOY_LAST_SUCCESS` line in `.alespec-env/deploy.env`), the confirmation question says that this is the **first run** of the chain, and a failure is a fault of the deploy chain (an environment fault), not of the cycle.
3. **PR branch: the PR round (`as-merge`, 09b).** After bringing in the main branch and the version bump, **the same validation skill runs** (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`) as on the developer's machine — the same tests, checks, `as-test-reviewer` and fix loop — only the round folder differs: `test-report/pr-validate/`. If the local green full round covers the same code, the round can be skipped (`skipped.md`). Whether the PR can be merged is stated by the **provider** (on GitLab the PR is a merge request, and its `detailed_merge_status` tells whether it can be merged — on an older GitLab, before 15.6, its `merge_status`, the conflict, the draft mark, the discussions and the state of the pipeline; the approval and the required pipeline come from the branch policy); on the isolated path `/as-merge` merges after a confirmation, on the centralized path, however, the CI goes only as far as the green check, and a human merges the PR. If the PR is merged on the provider's web page, `/as-finish-pr` (09c) closes the cycle on the developer's machine after the merge: it asks the provider whether the PR was merged, brings in the main branch, and gives the next step — the roadmap `✅` came in with the PR (`/as-create-pr` writes it). The dev test and the release belong to the **project's CI/CD**, outside the framework.

**The support-code cycle.** If the cycle changed only test support code (by the `## Test support code` table of `conventions.md` — a mock, a stub, a test app, a helper script), the cycle has no product change: the entry of `07` prints it (`PRODUCT-CHANGE: no`), and the validation closes with a support-code round, with only the quick tests (without the static layer, the code review, the heavy tests and the DoD gate); the end of the cycle (`09`, `09b`, the CI) does not bump the version (`VERSION_STEP=NONE`), the PR-less path does not deploy and does not run the dev test, the PR round runs a support-code round too. The details: [Conventions](conventions.md#test-support-code-what-is-not-the-product).

**The certificate in the local tests.** If the project says `HTTPS everywhere: yes`, HTTPS runs in the local tests too — on the mocks and the helper components as well —, with local certificates generated per run (`local-tls.py`), and for every HTTPS connection of the plan a positive (green with the trusted CA) and a negative (unknown CA, expired, wrong host name → refusal) test is recommended (the gate suggests it, it is not mandatory). So an error of the certificate handling shows in the loop of `07`, not in the deployed environment. If a local mock still runs without TLS, its address goes on the test plan's own exception list (`HTTP exceptions (tests)`), with a reason.

**Recommendation for the PR branch:** the branch policy should require two approvals, one from a **Tester** and one from a **Developer**, and earlier approvals should go stale when the PR gets a new commit. The framework does not enforce this — whether the PR can be merged is decided by the provider's policy.

**Which branch should I choose?** The PR-less branch is meant for a **POC, experimental, one-developer** project: one developer works, there is no parallel merge that would drift the cycle branch away meanwhile, and the local `07` is the quality gate — which is why there is no separate test round before the merge, and the deploy runs before the merge. **For more serious development the PR branch is recommended:** there a second pair of eyes (the Tester's and the Developer's approval) and a machine-run, repeatable round also protect the `main`.

**And every failure has to be channeled back** — this is the last element of the diagram, not a footnote: the report goes onto the **path of the cycle** (`test-report/<folder>/`, committed), if the project set one up, a `webhook` or `command` instance at the `after` anchors of the 09 phases sends a **notification**, and if the round waits for a human, a **`failed-validation-NN.md`** failure description is written: with the proposed phase and the command to continue. On the PR branch the loop fixes in the CI, and a human is needed only if the defect does not go away after three fix attempts, or cannot be fixed at all.

```mermaid
flowchart LR
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef fb fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    VP1["<b>1. validate (07)</b><br/>local dev machine<br/>tests + package-smoke + plugins + code review + test review<br/><i>proves: the implementation matches the spec</i>"]:::dev
    NOPR["<b>2. no PR: deploy + dev-test</b><br/>as-merge-deploy-test, before the merge<br/><i>proves: it works in the test environment</i>"]:::review
    PRV["<b>3. PR: the PR round</b><br/>as-validate into pr-validate/, with the fix loop<br/><i>proves: it still works merged with the main branch</i>"]:::review
    MERGE(["merge"]):::dev
    DEV["<b>dev deploy + dev-test</b><br/>project CI/CD — outside the framework"]:::out
    FB(["<b>back-channel</b><br/>report into the cycle folder · notification (after anchors) · failed-validation-NN.md"]):::fb

    VP1 -- "no PR" --> NOPR --> MERGE
    VP1 -- "PR" --> PRV --> MERGE -. "PR path only" .-> DEV
    VP1 -. "FAIL" .-> FB
    NOPR -. "FAIL" .-> FB
    PRV -. "FAIL" .-> FB
```

> **Closing the cycle.** Without a PR the cycle closes with the **dev test and the merge** (if the `Deploy status` is not `ready`, or the `End-of-cycle dev test` is `no` — the default —, with the merge alone after the local validation and the version bump: the dev deploy and the dev test then happen outside the cycle, on CI or by hand; with `needed` / `planned` it says so and recommends `/as-project-setup deploy`); on the PR branch with the **merge of the PR**. Without a PR at the merge; on the PR branch **after the green result of the merge gate, before the merge** (on the cycle's branch, so the closing is part of the PR and is on `main` too) the roadmap gets the `✅` mark, and the generated `cycle-status.md` shows the same. After a green dev test the skill writes the trace of the last successful deploy (date and version) into the `DEPLOY_LAST_SUCCESS` line of `.alespec-env/deploy.env`, and commits it together with the dev-test evidence. The parameters of the installation on the PR-less path live in one place: [conventions.md: Deploy to the test environment](conventions.md#deploy-to-the-test-environment-the-installation-in-one-place). On the PR branch, what comes after — dev deploy, dev test, release — is outside the framework ([The Ale-spec SDLC](alespec-sdlc.md), [Centralized SDD](centralized-ci.md)).

> *The earlier, full detailed process diagram lives on on its own page: [The detailed process diagram](process-diagram.md).*

## The plugin anchors by phase

Certain steps of the phases are **anchors**: the project's plugin instances (`.alespec-plugins/instance/<NN>-<name>/config.json`) can be bound to them, and the anchor runner (`plugin-run.py`) runs them. All 40 anchors of the catalogue run. Every phase has a `before_` anchor (at its start) and an `after_` anchor (before it closes), and where the phase has a natural inner step, an in-phase anchor too. Per anchor, where it is called, its folder and its consequence: [Plugins — the anchor reference](plugins.md#point-reference).

- **01 — managing cycles:** `cycle_open_sources` after the cycle's branch and folder are created, before the roadmap block is written — before it, if an instance is bound to the anchor, the phase asks for the Jira input (only with a `jira` instance: one key, a key list or `none`; with a `<jira>` branch-name template the main key goes into the branch name too, in one question) and the given pages (Confluence, wiki, SharePoint, …), and writes `cycle-sources.md`, which the anchor's instances read, and which it completes with the `child` / `linked` rows after the result of the `jira` instance; the source anchor: the reports of its instances are the source of the cycle block, the block records them in the `**Sources — cycle input:**` field line, and if the source fails, the phase asks (retry, continue without the source or stop); `after_cycle_open` — after the cycle folder is created, before the phase-closing commit; if it stops, no commit is made. If a `jira` transition instance (`transition_map`) is bound in the project, it moves the cycle's issues to the first status here (for example `In Sdd Spec`) ([Plugins — `jira`](plugins.md#jira)).
- **02 — spec:** `before_spec` once at the start of the phase; `spec_sources` after it, before the draft — the source anchor: the report of its instances (for example the business requirements of a Confluence space) is a mandatory source of the draft — the phase writes the pages given as sources of the spec into the *Given pages* table of `cycle-sources.md` before the anchor (with phase `02`), and the instances read that too —, the spec records it in a Sources subsection, and if the source fails, the phase asks (retry, continue without the source, or stop); `spec_review` as part of the quality check (every check is a new run; the phase fixes a fixable item and re-runs only the failed instance, with at most 3 attempts); `after_spec` after the user's confirmation, before the status write and the closing commit.
- **03a — code plan and 03b — test plan:** `before_plan_code` / `before_plan_test` at the start; after it the source anchor, `plan_code_sources` (design rules) / `plan_test_sources` (test-writing rules), as in `02` — with one Sources subsection in each half of the plan; `plan_code_review` / `plan_test_review` after the mechanical gate passes, the same way as `spec_review`; `after_plan_code` / `after_plan_test` before the close.
- **04 — tasks:** `before_tasks` and `after_tasks`.
- **05 — analyze:** `before_analyze`; `analyze_scan` at the start of every iteration of the self-healing loop, next to the mechanical gate — its fixable items go into the iteration's task list; `after_analyze` on success before the commit, on failure on the stop branch.
- **06 — implementation:** `before_implement` (a bound `jira` transition instance moves the cycle's issues to the implementation status here, for example `In Sdd Impl`); `implement_sources` after it, before the first task — the source anchor: the reports of its instances (coding and comment standards) are a mandatory source of the coding, its trace is the `## Sources — coding rules` subsection of `test-report/implement/check-log.md`, and on a failure the phase asks the same way; `implement_check` after the phase's tests, before the test-substance gate — the quick checks (lint, type check, quick secret scanner) as `command` instances; on a fixable item the phase fixes and re-runs the failed instance (at most 3 attempts); a check that did not even start (`FAIL_FATAL`) is only a warning: the phase may close, and validation does not make up for it; `after_implement`.
- **07 — validation:** `before_validate`, `validate_scan` and `after_validate`, in the [validation loop](self-healing-loops.md). A bound `jira` transition instance moves the cycle's issues to the validation status on `before_validate` (for example `In Sdd Validate`); in the CI it makes no transition here. The `FAIL_FATAL` of an `on_fatal: ask` instance on `validate_scan` does not stop the validation: the phase asks — retry (only that instance), continue without it (`--accept-skip`; the report and the closing message state in a `⚠` line that the check was skipped) or stop ([The anchor's consequence](plugins.md#consequences)).
- **08 — doc-sync:** `before_doc_sync` — a `confluence-docbridge` `design-input` instance reads the LLD again here for the drift comparison; `doc_sync_scan` after the doc consistency gate — every failure is a stop, and a human leads the fix (not a self-healing loop); `after_doc_sync` — a [`confluence-docbridge`](plugins.md#confluence-docbridge) `doc-sync` instance publishes the generated documents to Confluence here; a failed publishing is a `⚠` line, not a stop.
- **09 — merge, deploy, dev test:** `before_merge_deploy_test`; `before_deploy` before the deploy command, `after_deploy` after the green health check, before the dev test (for example the `zap` security scanner) — both run per deployment, and after a green fix loop `after_deploy` runs once more against the fixed instance; neither runs on a skipped deployment or in validation's trial and dev deploys; `after_merge_deploy_test` only warns.
- **09a — opening the PR:** `before_create_pr`, and `after_create_pr`, which only warns; a bound `jira` transition instance moves the cycle's issues to the review status here (for example `In Human Review`) — not on the stop branch (`--stopped`, no PR opened). **09b — merge:** `before_merge`, and `after_merge`, which only warns.

**The consequence.** At the `before_` and `after_` anchors, and at `doc_sync_scan`, `before_deploy` and `after_deploy`, every failure is a stop, and a human decides (except the `after_` anchors of the 09 phases marked above). When a phase stops, its `after_` anchor runs on the stop branch, where a failure only warns. A stopped anchor runs again when the phase is called again after the fix. Quick-flow and the small-change path run only `implement_check` ([Lightweight flow](lightweight-flow.md)).

**During an external review** (a PR / MR on the spec or the whole plan): the `before_` anchor runs once, and re-entry gets its recorded result; the review anchor (`spec_review`, `plan_code_review`, `plan_test_review`) runs at every quality check, on the review branch too, always as a new run; once the review is accepted, a fixable item at the review anchor is a stop — the document may no longer change, the next step is a new review round (`/as-external-review-create`); the `after_` anchor (`after_spec`, `after_plan_test`) runs only at the real close, which `/as-external-review-process` does on the cycle branch after the approval — not before the review branch's fix commit.

## The bugfix route — a bug that arrives out of turn
<a id="bugfix-route"></a>

A bug can come at any time — in the middle of a running cycle too. The entry point is **`/as-report-bug`**: it collects the bug material (expected and observed behavior, reproduction, the affected release, a **reproducing test** — mandatory for a full-flow fix, not in a bugfix quick-flow), gives a **verdict** with a research subagent (a real bug, expected behavior or a duplicate, with a severity and a suspect code path), and for a real bug **recommends**; the decision is the user's. The entry can also start from a brainstorm (`/as-report-bug brainstorm: NN`): the bug report is filled from the work file — from the facts found, the suspect code path and the plan of the repro —, and it asks only for what is missing. It looks for the open cycles on every branch, regardless of the current branch (`cycle-open.py --list-open`): with one active cycle it switches to its branch, with several it asks which one is running; a suspended cycle counts as running for the numbering. On a "not a bug" verdict there is no suspension: the bug report goes into the folder of the running cycle with the `Closed — not a bug` status, and the phases do not read it.

**A defect of the project or the framework getting stuck?** `/as-report-bug` is for a defect of the **project**. If the **framework** got stuck or behaved wrongly — it stopped with a failure description, its fix loop ran out, a manual workaround was needed, or a review showed that it routed wrongly —, **`/as-report-alespec-issue`** writes an analysis for the framework's developers (`.alespec-issues/`, after approval an issue in the framework's repository). The stopping closing messages remind of it in one line.

| Where the running cycle stands | Recommendation | What happens |
|---|---|---|
| open, the spec has not started yet (after `01`) | part of the running cycle | as in planning: `02` reads the bug report as an input |
| in planning (`02`–`04`) | part of the running cycle | `bugfix-XX/bug-report.md` in the folder of the cycle — `02`/`03a` read it as an input and incorporate it |
| past planning (`05`–`09`) | a separate bugfix cycle | the running cycle is **suspended** (everything committed + a `suspended.md` marker), and the `cycle-NN.M_bugfix_<slug>` cycle inserted **before** the running cycle starts from the main branch (before a running 13 `12.1`; with quick-flow `cycle-NN.M_bugfix_quick-flow_<slug>`) — the planned items do not shift |
| the running cycle is itself a bugfix cycle | part of the running bugfix cycle | `bugfix-XX/bug-report.md` in its folder — without a question: another bugfix cycle cannot precede a running bugfix cycle |
| only a suspended cycle stands (on another branch too) | a separate bugfix cycle | **before** the suspended cycle (`NN.M`), without a question and without a further suspension |
| a cycle that was once suspended for a bugfix cycle (after the synchronization too) | a separate bugfix cycle | **before** the cycle (`NN.M`), without a question — the place of a fix is decided once per cycle |
| no open cycle at all, on any branch | a separate bugfix cycle | with a main number (`cycle-NN_bugfix_<slug>`), without a question and a suspension; the planned items shift behind it |

**The place of a fix is decided once per cycle, at the first bug:** if the bug went into the cycle, later bugs may go there too (with the question by phase); if it got a separate bugfix cycle, no bug goes into the cycle's folder later either — not even after the synchronization: every further bug gets a bugfix cycle inserted before it, with a sub-number.

**Two aspects decide the recommendation:** the phase (the table), and whether **the bug belongs to the running cycle** (the affected cycle is the running one, or the suspect code path falls among the planned changes of the running cycle). For a bug of an earlier, released cycle the recommendation is the separate bugfix cycle even during planning: in the running cycle the fix would ship together with the feature, without a `PATCH` step. For the separate cycle a flow is recommended too: `quick-flow` if the fix is small, confined to one component and needs no architectural decision; the full flow if it touches several components, or changes the behavior as the spec states it.

The bugfix cycle runs through the usual way, and at the merge it bumps **`PATCH`**. Its closing message (`09`, `09b`, `09c`; without version control the `n/a` branch of `09`) **warns about the suspended cycle**: it names its branch and the phase where it stopped, instead of the next cycle of the roadmap it gives the synchronization command and the step expected after the synchronization, and offers to switch back to its branch (standing on the main branch, it gives the switch command — `git switch <branch>` — before `/clear`; if the branch is checked out in another worktree, the `cd` line). Then, back on the suspended branch, the first step is **`/as-synchronize`**: first it checks mechanically whether the bugfix cycle is already closed on the main branch (`✅` on its roadmap heading — if not, it stops, because the cycle would continue without the fix), then it brings in the fresh main branch, deletes the marker, and hands over to `05` — after most fixes it is a `PASS`, and the cycle continues where it stood. A suspended cycle does not occupy the implementation lane (only one cycle may implement at a time, but only active work occupies the lane), but while its marker stands, every phase skill stops. In detail: the [Fixing a bug](alespec-sdlc.md#fixing-a-bug) and [Synchronisation](alespec-sdlc.md#synchronisation--as-synchronize) sections of [The Ale-spec SDLC](alespec-sdlc.md).

## Inserting a cycle before the running one — an urgent, non-bug task
<a id="priority-cycle"></a>

If a **non-bug**, urgent task cannot wait for the end of the running cycle, the entry is **`/as-add-cycle-before-current`** (for a bug `/as-report-bug`). The new cycle goes **before the running cycle**, and **takes the number** of the running cycle: `cycle-13_priority_<name>` (with quick-flow `cycle-13_priority_quick-flow_<name>`), in the roadmap `## Cycle 13 — <title> (priority)`. The running cycle and every cycle not closed behind it — the branches of the parallel planning window and the planned items of the roadmap too — **move back by one** (the 13 becomes 14, the 14 becomes 15), the running one is **suspended**. The running cycle is the one in the `06`–`09` band (measured from its commits); if the band is empty, the cycle of the current branch. The running cycle **may stand in any phase** (`01`–`08`): if it has no `plan.md` yet (at the end or in the middle of `02`), that is no obstacle — the script prints the running cycle's existing documents with their status, and a missing one as *"not there yet — no obstacle"*.

**Why renumbering, not a sub-number:** a bugfix cycle goes before the running one with a sub-number (`12.1`), and the planned items do not shift — but there is no free number before a `12.1`, and several urgent cycles could not be lined up before each other. Renumbering allows any number: while a priority cycle runs, the command can be called again — then that one is the running cycle, and that one moves back (the new priority cycle becomes 13, the earlier one 14, the original 15).

**What happens on which branch.** A script does the renumbering (`cycle-renumber.py`), in one call: it renumbers every cycle that moves **on its own branch** — the folder and the branch get a new name, the roadmap headings and the references to them shift, the suspension marker goes into the running cycle's folder, and a `cycle-<new>: renumber (…)` commit records it. The trace of the renumbering is a shared, append-only log: `specs/renumber-log.md` — the same on every affected branch. The branch of the new cycle opens from the main branch, but it takes the roadmap and the log from the running cycle's branch. The script does not push: for branches already pushed it gives the commands (pushing the new branch, deleting the old one), and the skill runs them with one approval. The title line of the folder's documents gets the new number too (`# Cycle 14: <name>`); a quoted text of the roadmap (for example the title of an LLD chapter, `"Cycle 1 — Core"`) and a one-digit numbering (`cycle-1`) do not point to a cycle of the roadmap, so they stay.

**When it stops without a change.** The running cycle's work is committed first (the commit before the suspension takes the code too; a new file with the `--add` switch). It stops if a cycle that would move has an **open external review** (a `Waiting` / `Changes requested` result file): renaming the branch would delete the target branch of the PR — the review has to be finished or closed first. With the quick flow it stops if the project has no closed full cycle yet (`docs-generated/system-overview.md`): the first cycle can only be a full one. Both guards stop **before** the renumbering, so the running cycle is not left half suspended.

**The running cycle's code.** The priority cycle starts from the main branch: it does not see what the running cycle has made but not merged yet. The command therefore asks whether the task builds on that code; if it does, it recommends that the task come **after** the running cycle, as a planned cycle — the decision is the user's. If they still insert it, the dependency goes into the cycle's `cycle-design-input.md` (which part, and that the cycle has to make it itself), and the suspended cycle reconciles it at its return (`/as-synchronize`).

**The synchronization and the old-numbered commits.** After a renumbering the earlier commits of a cycle carry the old number (`cycle-13: 05-analyze`), and so do the new commits of the cycle inserted before it. So the framework searches a cycle's commits by its folder, based on the log: it finds the old-numbered commit, and does not mix in the one of the inserted cycle. The roadmap merge (`roadmap-merge.py`) first shifts the three versions by the rows of the log not yet on them — after that the pairing by number is correct.

**The return** is the same as after a bugfix cycle: the priority cycle runs through the usual way (at the merge `MINOR`, not `PATCH`), the closing message of the cycle end warns about the suspended cycle, and the first step on the suspended branch is **`/as-synchronize`**. The difference from the bugfix route: there a sub-number (`12.1`) and `PATCH`, the planned items do not shift; here renumbering and `MINOR`, the running cycle and the ones behind it move back. For a cycle suspended only because of a priority cycle nothing has been decided about the place of a fix yet: at the first bug the question stays.

## The write boundary of the planning phases

`02`, `03a`, `03b` and `04` — the fixing agents of `05` and phases 1–2 of the quick-flow too — **write nothing outside the cycle folder**: no source, configuration, template, script, no `conventions.md`, no `docs-generated/`, no other cycle's folder, **even if the user explicitly asks.** The only exception belongs to `02`: the removal row of the spec's temporary constructs, into the roadmap. Any phase may append to the input sections of the roadmap, and **may close an existing item in the `spec-input-for-upcoming.md` of another cycle** (`[x] … → taken over / incorporated / handed on / discarded: …`, the text unchanged) — nothing else there either.

If the user asks for a file to be changed during planning ("let's rewrite the template too"), that is a **specification request**: it goes into the phase's own document with the concrete content (what, in which file, to what), and the agent says that it wrote it into the plan and `06` will carry it out. `02` writes it into `spec.md` as behavior or an acceptance criterion, `03a` as a `[P-…]` entry among the planned changes, `03b` for a test artifact (test file, fixture, mock) likewise as a `[P-…]` entry, `04` as a task.

**If the request affects `conventions.md`** (a gate setting, a test command), the phase has its way decided with one question, with a recommendation: **part of the cycle** (it moves together with the code of the cycle — a new report row, a new test category): the plan records it, `06` carries it out, the gate runs again in the same cycle; **a project convention**: the phase does not touch the file, does not write it into the plan either, but gives a command to copy — `/as-project-setup <section> <the request in one sentence>` (for example `/as-project-setup test-report the coverage report should go into the report table`; setting up a plugin instance: `./alespec plugin update 01-sonar-local`); a longer request affecting several sections it writes into the `.alespec-requests/conventions-NN.md` file, and the command is `/as-project-setup request: .alespec-requests/conventions-NN.md`. Every phase and helper command that may not write `conventions.md` gives the same command (the validation, the doc-sync, the small-change path, the brainstorm, the framework issue report) — see [conventions.md](conventions.md). **One exception, without a question:** if at the start of `03b` the dry gate run of the planned categories finds a category missing from the dictionary of `conventions.md`, `03b` writes the `.alespec-requests/conventions-NN.md` request itself (the growth of the dictionary, the run rows — the gate prints the proposal), and prints the exact command.

A script guards the boundary: before committing, the `phase-commit.py` call that closes the phase runs `write-scope-check.py`, which lists the changes outside the cycle folder (the uncommitted working tree and the own commits of the cycle branch since the previous phase-closing commit). On a hit the call stops without a commit, and the phase asks, file by file, what to do with it (the user's own file stays, and the repeated call leaves it out with `--keep`; the agent's is restored) — there is no automatic restore. After that the call looks for a list written into one line in the new lines of the folder of the cycle (`list-format-check.py`): on a hit it stops without a commit, with the lines, the phase breaks them into a list with one item per line, and calls again ([Quality gates](quality-gates.md#lists-one-item-per-line-list-format-checkpy)). Before the successful close of a validation (`07`, the validation of the quick-flow) the call also runs the closing gate of the validation (`validate-gate-check.py … --stage close`): with a red gate there is no commit, so a validation closed by hand, skipping its steps, cannot get in. After staging it also compares the validated code with the code to commit: on a difference it stops without a commit, with the action per file (an untracked product of a test run → a `.gitignore` line; a new source file left out → `--add`; changed code → a new round). Every phase-closing commit stops on a foreign, untracked path under `specs/` ([Quality gates](quality-gates.md#the-validated-code-and-the-committed-code-phase-commitpy-run-testspy)).

**Who asks what in the plan.** `03a` asks about the code, and **neither asks nor writes anything about tests**; all test-related discussion belongs to `03b`, and the **E2E test strategy** is the first, mandatory question of `03b`.

**The architecture in the plan.** The "reference the decision — write out the execution" rule holds for the architecture too: that the project is layered, and which processing model it follows, is a decision (the `## Architecture` section of `conventions.md`); which change goes into which layer in this cycle, and which way the call passes through them, is execution — so `03a` writes the `### Architecture in the cycle` subsection into every plan, and with a layer table the `Layer:` field into every `[P-…]` entry. "No prescribed architecture" may only stand with the stated `none prescribed` line of the section; on a missing section the entry of the phase stops and gives the `/as-project-setup architecture` command.

**A cycle that affects the deployment.** If the cycle affects the manifest or the configuration of the runtime environment — anything that is not a plain package swap: a configuration key in the deployment set, a new secret, a new environment variable, a certificate, a domain —, `03a` states it in the `Deployment` subsection of the plan (`Affects deployment: yes — <what changes>`), and **asks whether the validation should try out the deployment** — the answer is recorded by the `Deploy trial during validation: yes | no — <reason>` field next to it (the question always recommends `yes`). With `yes` trying out the deployment becomes **the cycle's own, tested task**: the full round of the validation runs a trial deploy (without a trial target, a deployment-like `package-smoke`; if the project asks for it, a dev deploy too), it is not the dev test at the end of the cycle that discovers it. With `no` the trial deploy, the `package-smoke` row and the dev deploy are skipped on the developer's machine (the step table states it with the plan's decision), and next to the reason one sentence on the remaining risk: without PR a fault of the deployment set shows up at the earliest in the deploy at the end of the cycle; on the PR path the PR round still runs a trial deploy in CI. An older plan without the decision field stops at the entry of the validation: a drift adds the field, based on the User's answer. The gate recognises it from the conditions of the `## Deploy-affecting changes` section of `conventions.md` (a `[P-…]` file matching a `files` pattern; a row of the `Configuration lifecycle` table that triggers a `config` condition): next to a signal a missing field or a `no` stops the planning.

**The cycle that builds the build system.** If `conventions.md` has a `planned — <command>` row (the setup recognized the stack, but the build or a part of it — for example the JUnit reporter — does not exist yet; `conventions-check.py planned` lists them), `01` writes it into the next cycle's `cycle-design-input.md` as a mandatory item. `03a` states it in the plan's header (`The cycle builds the build system: yes`), and gives a `[P-…]` section for the build files and the planned rows of `conventions.md`; the machine table of `03b` writes the real command (with the working directory). `06` rewrites the row to the real command, the probe runs in the validation of `07`. While a `planned` row is open, `07` and `09` stop on it with the fixing command. Under the build section (`[P-BUILD]`) `03a` writes a **build consumer inventory**: one line per command the planned build has to run — the `planned` rows, the commands of the plugin instances bound to an anchor that runs until the end of the cycle (`implement_check`, `validate_scan`) and the test framework —, with the dependency or build plugin that makes it runnable, or `not in this cycle — <reason>`. The plan's gate measures that the inventory is there and that the Maven, Gradle and npm plugins of the commands stand in the build section or among the new dependencies; if not, `03a` fixes it itself (in training mode too).

**The deployment in the plan.** If the `Dev deploy` cell of a row of the `Configuration lifecycle` table names a source injected at deploy time (environment variable, secret, ConfigMap/Secret, template parameter, Helm value, mount), the cell must hold a `[P-…]` reference that changes the deployment template, or the file of the existing template (`file` or `file:line`) — otherwise the setting would exist only locally. The form is guarded by the mechanical gate of `05` (`Must fix`), the content by `as-analyzer-exec`: does the `[P-…]` really change the template, and for a secret, is its name in the `Required secrets` field of the deploy section.

**External review of the spec and the plan (optional).** On the complete, but not yet set to done spec (`02`), or on the whole plan (the code plan and the test plan together, at the end of `03b`; the code plan alone is not reviewed) the user can ask for a PR (on GitLab an MR) from the cycle branch (`/as-external-review-create`, only on GitHub and GitLab): the document is first taken off the cycle branch, then goes onto a review branch (`<the cycle branch>--review-<02 | 03b>`) — so the PR shows the whole document, as a new file, and for the review there is no `spec.md` / `plan.md` on the cycle branch —, the document's status becomes `Under PR review`, the PR is opened to the cycle branch, and the result file (`<spec|plan>-pr-result-<N>.md`) goes into the folder of the cycle. From then on the cycle is locked: the entry of every other command stops, and next to the PR it gives the `/as-external-review-process pr: <N>` command (except the subject's own phase for the incorporation, the commands outside the cycle and abandoning the cycle). The review branch is not a cycle branch: the list of open cycles skips it. `/as-external-review-process` is run by the PR's author: it goes through the colleague's comments one question at a time, and writes what to change as items (`Rnn`) into the result file; the subject's phase incorporates the items on the review branch, commits and pushes the fix to the same PR (`phase-commit.py --phase external-review`, with the write boundary of the phase), and does not close. Under review only the document (and the files that belong to it, written by machine: the result file, the review points' output, `cycle-status.md`, `ale-spec.version`) may change: both the commit and the closing stop if something else changed. When a colleague has approved the PR after the review branch's last commit and every item is incorporated, the process merges the PR, switches to the cycle branch, deletes the review branch (locally and on the remote), and closes the phase the usual way. A PR closed without merging is a rejection: the draft comes back to the cycle branch with the `Draft` status, and is incorporated there. **In a training installation** (`--training-mode`) the same: `02`, `03a` and `03b` ask nothing about the content, but at the closing question of `02` and `03b` an external review can be asked for, and from there the route is the same. The details: [The files of a cycle](cycle-artifacts.md).

## Failure descriptions, reopening and a main branch that moved ahead

**The cause of a failure description: verified or an assumption.** A failure description does not inherit the cause of its predecessor, and its header states whether the cause is verified (an output of a check in the evidence folder or a `file:line` proves it) or an assumption (then the first task is verifying it) — the `failed-validation.py check` gate measures it before the commit.
<a id="main-ahead"></a>

**When the main branch is ahead.** At the start of every phase skill, `main-ahead-check.py` checks whether the main branch moved ahead under the cycle branch. If it did, the phase **stops**, prints the fact and the newest commits, and offers the copy-ready `/as-synchronize` command. `00`/`01`, the helper commands outside a cycle and the CI run do not stop on this; neither does the cycle end here, but in its own step: the PR branch (`09b`) brings in the main branch itself, the PR-less one (`09`) stops at its own check (`pr-round.py fresh`) and gives the commands of the synchronisation and the re-validation. Before it, the same call checks the format of `conventions.md`, the suspended cycle and the undecided fields the skill needs — these stop in CI too ([Quality gates](quality-gates.md)). The three branches of the synchronization (after a bugfix returns, a bugfix in the running cycle, and "the main branch is simply ahead") hand over according to where the cycle stands: after the analysis to `05`, in planning to the next phase, in a quick-flow cycle to the quick-flow ([The Ale-spec SDLC: Synchronisation](alespec-sdlc.md#synchronisation--as-synchronize)).

**The route of reopening.** When a finished phase gets a new input — a `Recorded` bug ticket (`bugfix-XX/`) or an `Open` **`failed-validation-NN.md`** failure description — the phase **reopens its own document** (`Draft`; `03b` opens to `Ready for test planning`, `06` to `Ready for implementation`), incorporates the input, writes the status of the input as `Incorporated`, and the chain then runs through the following phases. If the input is meant for an earlier phase, the phase stops and points there.

**The `failed-validation-NN.md`.** When a check waits for a human — the validation stopped (after three fix attempts, or because the defect cannot be fixed), the fix loop of the dev test stopped (ran out, not fixable, or an environment error), or the PR round stopped — a failure description is written in the folder where the round ran (`validate/`, `pr-validate/`, `dev-test/` — here it refers to `diagnostics.log`, and on the first run of the deploy chain it describes an environment fault, without a phase): what failed, why the loop stopped, what it tried, in which phase the defect may be, and the **command to continue** (`input: @…/failed-validation-NN.md` — in the closing message `phase-close.py` chooses it from the `Suggested phase` field: code → `/as-implement`, generated documentation → `/as-doc-sync`; for a drift proposal and at the drift limit there is no command, the decision is the user's). Its life runs `Open` → `Incorporated` → `Closed`: the incorporating phase writes `Incorporated`, the next green run of the check closes it. The number is continuous within a folder and is not reused. **The validation does not change the status of a planning document** — the description is the input, and the receiving phase decides about its own document. Locally the console, on the PR the PR comment prints the whole continuation prompt. **The failure description describes a real stop** (an external cause, the loop does not converge, the drift limit, the missing approval in the PR round): an error of the plan and the spec is not a failure description but a mechanical fix or a drift (4.6) — the receiving phase of a failure description is `06` (only for a **code-level** decision) or `08` (generated documentation); a decision at the level of the spec / `DoD` is a `drift-NN`. **A classification runs before the stop:** if an open `Must fix` is a content error — among them if the correct fix clashes with the text of an approved `DoD-NN` (the `[spec-conflict: DoD-NN]` marking of the review) —, the validation opens a drift and does not stop; the used-up three fix attempts do not exclude this. Next to a marked item the failure description cannot suggest `06` (`validate-gate-check.py` fails). **No output of the validation sends anyone back to specifying or designing** — neither the failure description, nor the closing message, nor the report of an agent.

## A change to the approved spec and plan: a mechanical fix or a drift

The spec and the plan go through a serious approval, so after the approval **no phase sends the user back** to the spec or the planning phase. **The approval** is the user's explicit confirmation — and if they asked for an external review, the accepted review too: someone other than the author approved the PR after the review branch's last commit, and `/as-external-review-process` merged it into the cycle branch (the author's own merge without an approval can be accepted only with the user's explicit override, with who and why). Then the process closes the phase on the cycle branch; a change after the approval is a new review round (the closing commit measures this). There are two routes:

- **A mechanical error** — what does not change what the cycle has to deliver, what we test and what the expected result is: a typo, a cross-reference, a command cell of the machine-readable run table, a difference between two documents in favour of the approved value, and adding a run prerequisite proven during the run (an environment variable, a start flag, a port) to the `E2E infrastructure` / `Environment coordinates` section of the plan, if it does not change the behaviour. Any phase fixes it in place without asking (`05`, `06`, `07` and its fix round too), and `tasks.md` at any time. Whether the fix really was mechanical is decided by a machine: `contract-guard.py` compares the **structure** of the old and the new document (the `DoD` rows, the expected result of the `TS-NN` blocks, the content columns of the run table and the selector of the command), with the same parsers the gates read with.
- **A content change** — something cannot be implemented the way we designed it; something was missed; a new requirement came. This is a **drift**: a numbered (`drift-NN`, cycle-level), reason-categorised (`not feasible` · `missed` · `new requirement`) change approved by the user in order (spec → plan → tasks). The drift files (`spec-drift-NN.md`, `plan-drift-NN.md`, the `## drift-NN` section of `tasks.md`) live separately until the approval; after it the change is incorporated in place in the document with a `(drift-NN)` marker, with a `Changes` log at the end of the document — so every script reads the fresh state. A `DoD` weakening is stated by the drift file in a highlighted line.

A drift is created by `06` (the plan cannot be implemented that way because of reality), by `07` (the validation finds a content gap, or the correct fix clashes with the text of a `DoD-NN` — the `[spec-conflict: DoD-NN]` marking of the review —, or the fixer agent escalates: the escalation and the question of the fixer always go to the orchestrator, and the classification decides; the tasks of the drift are done by `as-implement-fixer`, then a new full round comes, the counter restarts; a drift can be opened even after the three fix attempts are used up) and by the user's request (re-running `02`/`03` on an approved document, after `05` closed). In the PR round there is nobody to approve: there the validation writes a drift proposal and stops for a human decision (`pr-round.py` classifies this not as exhaustion but as a human decision, even if the three attempts are used up). With a pending drift `06`, `07`, `08` and the end of the cycle do not start (`drift-check.py`); in the validation at most three drifts can be born per cycle. There is no drift in the quick-flow: the validation fixes `spec-plan.md` directly, and a silent weakening of the tests is signalled by `contract-guard.py` there too. **Information meant for the next cycle** is not a drift: it goes into the `Input from prev cycle` subsection of the target cycle in the roadmap at once, by appending (if the target cycle is not in the roadmap yet, into the `Input for future cycles` section, which `as-add-cycles` assigns). If the item is meant for the **next** cycle and carries more concrete data than one sentence (a field list, error cases, an example request / response), the detail goes into the `spec-input-for-upcoming.md` of the own cycle, and only a one-line pointer into the roadmap: `as-add-cycles` takes it over when it takes up the next cycle (from the file of the previous cycle, and as a safety net from every other cycle folder) into the `spec-input-from-prev.md` of the new cycle; if the next cycle had already been taken up, its `02` follows the pointer and works from the source file.

**Sending back in the planning stage.** If a later planning phase (`03a`, `03b`, `04`) finds a gap in the closed document of an earlier phase, one without which it cannot work on and which it does not fill itself (a test case missing from the spec, a coordinate from the code plan, the basis of a task from the plan), `input-from-next.py` writes the reason into a hand-over file — `spec-input-from-next.md` for the spec phase, `plan-input-from-next.md` for the code or the test plan —, every gap in one batch (at most two batches per pair; over the limit the phase decides with an assumption, or asks one question with a recommendation; a contradicting sentence and an execution detail it decides as an assumption from the start), says where it wrote it, gives the command of the target phase, and stops; its own half-done document stays in the working tree. The target phase sees the open item as an open input: it reopens its document, works the gap in, closes the item, and its closing message gives the command of the sender. While the item is open, the gate of the plan stops on it. A small gap — a table row, a coordinate, a marking, tightening a DoD or test-case sentence, without production code — is not sent back by `03b`, not even when its entry gate (the gate of the code plan) finds it: it shows the change (current → new, a one-sentence reason), writes it in itself on one approval, and leaves a trace as a closed question; a send-back and a stop are only due for a substantive change (a new production `[P-…]`, architecture, a new or dropped requirement), or if the user chooses so. This lives only until the analysis (`05`) closes — after that a change of the approved document is a drift ([Cycle artifacts](cycle-artifacts.md)). In a training installation there is no sending back: the phase decides itself, and the decision is a closed question in its own `*-questions.md`.

## Example prompt flow (walking through one cycle)

This is the detailed version, with the interaction of every phase; a shorter walk-through taken from a real run (the command, the file made and the closing message per step): [Quick start](quick-start.md).

Walking through a concrete cycle, `cycle-02-oidc-login`, in the order of the prompts. `00`/`01` are a **one-off** setup, `02`–`09` repeat **per cycle**. Start every phase with its own starting prompt, in a **new chat session**; replace `<cycle-name>` and the other placeholders. In the block below, the `→` lines mark the interaction taking place in the phase (interview, approval, loop).

```
# ①  00 — Project setup  (first for an empty project; can be re-run at any time)
Run the command: `/as-project-setup`  (without an argument — the project setup records only conventions; the description of the feature belongs to `01`)
   → proposals from the repo → 5 core questions with a recommendation (git, tech stack, test stack, test execution, static and security checks) → the 01-sonar-local plugin instance, without a question
   → the other fields in one table of proposed values (T01–T13), one approval (`all ok`, or per row; any row may be `undecided`)
   → probes for the filled rows → conventions.md; the closing message lists the `undecided` rows with the fill-in command (`/as-project-setup <section>`)

# ②  01 — Managing cycles
Run the command: `/as-add-cycles input: New cycle — OIDC login for the web frontend`
   → name proposal: cycle-02-oidc-login (the number comes from cycle-open.py --next) → "ok" → specs/roadmap.md (Done) + the cycle folder + the cycle branch (cycle-open.py --create)
   → if a planned item not started yet stands in the roadmap: one question — a new cycle (the planned ones are pushed behind it), or starting a planned item (cycle-open.py --create <name> --planned NN)
   → if an instance is bound to the cycle_open_sources anchor: the Jira input (a key, a key list or `none`) and the given pages → cycle-sources.md → the anchor's reports are the sources of the cycle block

# ③  02 — Writing the spec
Run the command: `/as-write-spec input: @specs/roadmap.md`
   → at most five questions with a proposal + the assumptions in one itemised approval (`all ok`) → answers → "the spec is ready, go" → spec.md (Ready for planning)
   → the phase's own sentence with the link of spec.md, then the closing message (the output of phase-close.py, the end of the answer): the commit line → the description of the next step:
     The description of `/as-write-code-plan`: https://github.com/alerant/ale-spec/blob/<tag>/docs/en/skills-and-agents.md#as-write-code-plan
     → /clear, then /as-write-code-plan …

#     (optional) external review on the spec, instead of the confirmation:
#     /as-external-review-create → the spec off the cycle branch, a PR to the cycle branch (the whole spec), the cycle locked; after comments /as-external-review-process pr: <N> (interview)
#     → /as-write-spec (the items on the review branch, pushed to the same PR) → after approval /as-external-review-process pr: <N>: merge, the spec closes on the cycle branch

# ④  03a — Writing the code plan
Run the command: `/as-write-code-plan input: @specs/cycle-02-oidc-login/spec.md`
   → questions about the code, with a proposal, in one round (it asks nothing about tests); the small technical defaults in one approving question → answers → "approved" → plan.md (Ready for test planning)

# ⑤  /clear, then 03b — Writing the test plan (into the same plan.md)
Run the command: `/as-write-test-plan input: @specs/cycle-02-oidc-login/plan.md`
   → the phase ITSELF runs the gate of the code plan → one question round with proposals, the first question being the mandatory E2E test strategy → TS-NN scenarios (a small gap in the code half or in the spec: current → new, fixed in place on one approval) → "approved" → plan.md (Ready for tasks)

# ⑥  04 — Writing the tasks
Run the command: `/as-write-tasks input: @specs/cycle-02-oidc-login/plan.md`
   → "go" → tasks.md (Ready for implementation)
   → (in a training installation 02–04 do not ask: the model decides; 02, 03a, 03b close after the gate with one question — the confirmation, at 02 and 03b an external review too —, 04 without a confirmation; the closing message with the table of the decisions)

# ⑦  05 — Analyze
Run the command: `/as-analyze input: @specs/cycle-02-oidc-login`
   → cross-phase check; if there is only `Must fix`, the fix starts at once; from the `Suggested` / `Nice to have` items YOU choose what it should fix → self-healing loop → analyze-report.md (PASS)
   → (in a training installation: two analyses, a single round, without fixing; a Must fix left → PASS (training acceptance), the open items go to 06: implement-input-from-prev.md)

# ⑧  06 — Implementation
Run the command: `/as-implement input: @specs/cycle-02-oidc-login/tasks.md`
   → code + progress in tasks.md → the phase's tests + implement_check anchor (quick checks, plugin instances) → tasks.md (Ready for validation)

# (at any time after 05, an unnumbered step) — the manual test plan
# Run the command: `/as-manual-test-plan input: @specs/cycle-02-oidc-login`
#    → manual-test-plan.md (in Planned or As-built mode) — not a phase, it changes no status

# ⑨  07 — Validation
Run the command: `/as-validate input: @specs/cycle-02-oidc-login`
   → entry lint (with a ready deploy a package-smoke row or an exception) → before_validate → fast tests → validate_scan anchor (plugin instances, plugin-run.py) + code review (as-reviewer subagent) → heavy tests + DoD → test review (as-test-reviewer);
     on FAIL a self-healing loop → PASS → status of spec/plan/tasks: Done
   → (in a training installation: at most two rounds with one fix, without a test review, a trial deploy and a dev deploy; then a training acceptance — on an unfixable stop one question: closing with a training acceptance)

# ⑩  08 — Doc-sync
Run the command: `/as-doc-sync input: @specs/cycle-02-oidc-login`
   → updating docs-generated/ + the objective gate → consistent documentation

# ⑪  09 — Merge and deploy test  (the PR-less path; with a PR on the isolated route: /as-create-pr → /as-merge, on the centralized route: /as-create-pr → the CI)
#     (the PR-based closing in isolated mode, with the project's own CI: see the "Installation" example of the quick start — in training mode too)
Run the command: `/as-merge-deploy-test input: @specs/cycle-02-oidc-login`
   → gates (status + clean review + doc-sync) → check the main branch (moved: a stop with the synchronisation and validation commands) + version bump
   → before_deploy anchor → deploy to the test environment (if the `Deploy status` is `ready` and the `End-of-cycle dev test` is `yes`; the first run of the chain is flagged) → health check → after_deploy anchor → dev test
     three choices at the confirmation: deploy · no · the deploy is skipped, the dev test runs on the running instance
       (the running version printed; if the plan says "The cycle deploys itself: yes", the skip is recommended —
        the trace in dev-test-report.md, DEPLOY_LAST_SUCCESS is not written)
     + only after an environment error (failed-validation.py env-open): the dev test is skipped, with a reason —
       a machine-written line in the report, the failure description is closed, the merge confirmation "without a dev test"
     on failure: Failure diagnostics → dev-test/diagnostics.log (without a rollback) → FIX LOOP, without intervention
       (/as-validate round-folder: dev-test: fix → tests → validate_scan + code review → trial deploy →
        dev deploy with the bumped version + health check + dev test, without a question) → when green: report gate + DEPLOY_LAST_SUCCESS;
       when the loop runs out / on an environment error: rollback + restore the bump + failed-validation-NN.md
   → merge (with manual confirmation) → closing the roadmap + cycle-status.md (its "Result" part: what was done, what proves it, per bug report whether the fix is verified, what was left open, the result of the merge)
```

The next cycle (`cycle-03-...`) starts with `02` again — `00`/`01` do not repeat.
