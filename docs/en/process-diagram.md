# The detailed process diagram

← [Back to the main page](../../README.md) · [Page index](README.md)

The detailed diagram below shows the exact transitions between the individual phases, the input/output files, the points of user interaction (User Input), and the feedback loops that kick in when something fails.

```mermaid
flowchart TD
    %% Styling definitions
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef decision fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    subgraph Setup ["<b>⚙️ PROJECT SETUP (ONCE)</b>"]
        P00["00 — Project setup (as-project-setup)"]:::setup
        P00_Loop{"Any questions left?"}:::decision
        DocConv["conventions.md"]:::doc
        In00(["User Input: project goals & answers"]):::userInput

        P01["01 — Managing cycles"]:::setup
        P01_Loop{"Any open questions left?"}:::decision
        DocRoadmap["specs/roadmap.md (Status: Done)"]:::doc
        In01(["User Input: HLD/LLD or description, Jira key, given pages"]):::userInput
    end

    subgraph Design ["<b>📐 DESIGN PHASE (PER CYCLE)</b>"]
        P02["02 — Writing the spec"]:::design
        P02_Loop{"Any questions left? (spec-questions.md)"}:::decision
        DocSpec["specs/cycle-NN-*/spec.md (Status: Ready for planning)"]:::doc
        In02(["User Input: cycle selection & spec answers"]):::userInput

        P03a["03a — Writing the code plan"]:::design
        P03b["03b — Writing the test plan"]:::design
        P03_Loop{"Any questions left? (plan-questions.md)"}:::decision
        DocPlan["specs/cycle-NN-*/plan.md (Status: Ready for tasks)"]:::doc
        In03(["User Input: design answers"]):::userInput
        ExtRev(["External review — PR / MR on the spec or the whole plan (optional)<br/>/as-external-review-create → the cycle locked<br/>/as-external-review-process: interview, incorporation on the review branch"]):::userInput

        P04["04 — Writing the tasks"]:::design
        DocTasks["specs/cycle-NN-*/tasks.md (Status: Ready for implementation)"]:::doc

        P05["05 — Analyze"]:::design
        P05_Check{"Consistent? (analyze-report.md)"}:::decision
        DocAnalyze["specs/cycle-NN-*/analyze/analyze-report.md (PASS/FAIL)"]:::doc
    end

    subgraph Development ["<b>💻 IMPLEMENTATION & VERIFICATION (ITERATIVE)</b>"]
        P06["06 — Implementation"]:::dev
        P06_Loop["Developing the code + recording progress in tasks.md"]:::dev
        DocTasksReady["specs/cycle-NN-*/tasks.md (Status: Ready for validation)"]:::doc
        In06(["User Input: starting the implementation of the cycle"]):::userInput

        P07["07 — Validation and code review"]:::dev
        P07_Run{"Tests & the validate_scan anchor<br/>(tests: as-test-runner subagent,<br/>plugin instances: plugin-run.py)"}:::decision
        P07_Review{"Green tests → code review<br/>(as-reviewer subagent, RV1)"}:::decision
        DocReport["specs/cycle-NN-*/test-report/validate/<br/>validation-report.md<br/>+ round-NN/ (code-review.md, test-review.md, reports,<br/>plugins/&lt;anchor&gt;/&lt;instance&gt;/result.json)"]:::doc
        P07_Check{"Successful? (PASS)<br/>green tests + clean review<br/>+ clean test review (as-test-reviewer)"}:::decision

        P08["08 — Doc-sync"]:::dev
        P08_Plan["as-doc-sync-planner subagent<br/>→ doc-sync-plan.md (per-file plan<br/>+ finished replacement-text patch)"]:::doc
        DocGen["docs-generated/ (system-overview, architecture, CHANGELOG, design-drift, README)"]:::doc
        P08_Gate{"Objective consistency gate green?<br/>(DS22 — ds22-gate-check.py<br/>+ TC8 — tc8-gate-check.py)"}:::decision

        P09["09 — Merge"]:::dev
        P09_DocCheck{"Code changed since 08?"}:::decision

        Merge["Merge (a local merge by the Merge type, or a PR — per the Merge strategy of conventions.md)"]:::setup
        In08(["User Input: merge confirmation"]):::userInput
    end

    %% Connections
    Start([Start]) --> P00

    %% User Inputs
    In00 --> P00
    In01 --> P01
    In02 --> P02
    In03 --> P03a
    In03 --> P03b
    In06 --> P06
    In08 --> Merge

    P00 --> P00_Loop
    P00_Loop -- "Yes" --> P00
    P00_Loop -- "No (Closed)" --> DocConv
    DocConv --> P01

    P01 --> P01_Loop
    P01_Loop -- "Yes" --> P01
    P01_Loop -- "No (Done)" --> DocRoadmap

    DocRoadmap --> P02
    P02 --> P02_Loop
    P02_Loop -- "Yes" --> P02
    P02_Loop -- "No" --> DocSpec

    DocSpec --> P03a
    P03a -- "code half done (Ready for test planning)" --> P03b
    P03b --> P03_Loop
    P03_Loop -- "Yes" --> P03b
    P03_Loop -- "No" --> DocPlan
    P02_Loop -. "external review (optional)" .-> ExtRev
    P03_Loop -. "external review of the whole plan (optional)" .-> ExtRev
    ExtRev -. "approved → the process merges and closes" .-> DocSpec
    ExtRev -. "approved → the process merges and closes" .-> DocPlan

    DocPlan --> P04
    P04 --> DocTasks

    DocTasks --> P05
    P05 --> DocAnalyze
    DocAnalyze --> P05_Check

    %% The analyze self-healing loop (05)
    P05_Check -- "FAIL" --> P05_Fixer["fixer subagent<br/>(02/03/04 fix mode, [analyze-loop])"]:::design
    P05_Fixer -- "the fixer collects open questions<br/>(*-questions.md)" --> P05_Q(["User Input: PHASE/Knn answer<br/>(asked by the orchestrator)"]):::userInput
    P05_Q --> P05_Fixer
    P05_Fixer -- "downstream re-derivation<br/>02→03→04 (reconciliation)" --> P05
    P05_Check -- "max X=3 reached without PASS" --> P05_Stop["Loop abandoned → analyze-report FAIL<br/>(the marker stays) + human decision"]:::doc
    P05_Check -- "PASS (marker removed, 1 commit)" --> P06

    P06 --> P06_Loop
    P06_Loop --> DocTasksReady

    DocTasksReady --> P07
    P07 --> P07_Run
    P07 -- "PRODUCT-CHANGE: no + QUICK-CATEGORY: yes<br/>(only test support code changed)" --> P07_Support["support-code round: only the quick tests<br/>(without the static layer, code review, heavy tests, DoD)<br/>green → PASS · red → the fix loop, then a support-code round again"]:::dev
    P07_Support --> DocReport
    P07_Run -- "green (steps 1-3 of the full round)" --> P07_Review
    P07_Run -. "failed test / plugin item / DoD<br/>(the review does not even run)" .-> DocReport
    P07_Review --> DocReport
    P07_Review -- "full round, the cycle affects deployment, and the plan decides yes" --> P07_Sandbox["trial deploy: .alespec-hooks/sandbox.sh<br/>down → up → smoke → (diag on a failure) → down<br/>into a trial target — it does not touch the running dev instance"]:::dev
    P07_Sandbox --> P07_DevDeploy["dev deploy, if the project asks for it: run-tests.py --dev-deploy<br/>deploy → health check → dev test on the shared dev environment<br/>(one confirmation at the start of the run; rollback only at a stop)"]:::dev
    P07_DevDeploy --> DocReport
    P07_DevDeploy -. "exit 4: environment error → stop + rollback" .-> P07_Stop
    P07_Sandbox -. "exit 4: environment error → stop<br/>(not counted, no fixing agent)" .-> P07_Stop
    DocReport --> P07_Check

    %% The validate self-healing loop (07) — tests AND review in one loop
    P07_Check -- "FAIL: test / plugin item / DoD / trial deploy / dev deploy<br/>(the fixer: field of the item — a plugin item<br/>always comes here outside the PR round)" --> P07_Fixer["as-implement-fixer subagent<br/>(06 fix mode, [validate-loop])<br/>work list: round-NN/validate-task.md"]:::dev
    P07_Check -- "FAIL: Must Fix finding (MF-NN)<br/>(fixer: as-review-fixer)" --> P07_RFixer["as-review-fixer subagent<br/>(06 fix mode, [validate-loop])<br/>work list: round-NN/validate-task.md"]:::dev
    P07_Fixer -- "fix done → light round,<br/>then a full confirming round" --> P07
    P07_RFixer -- "fix done → light round,<br/>then a full confirming round + re-review" --> P07
    P07_Fixer -. "escalation / question → to the orchestrator" .-> P07_Classify
    P07_RFixer -. "escalation / question → to the orchestrator" .-> P07_Classify
    P07_Check -- "a MECHANICAL error of the plan / spec<br/>(a command cell, a typo, a proven e2e prerequisite — VD3b)" --> P07_Mech["the validation fixes it in place<br/>(contract-guard.py decides whether it is mechanical)"]:::dev
    P07_Mech -- "the same round again" --> P07
    P07_Check -- "an open Must fix — BEFORE the stop" --> P07_Classify{"VD3b classification: content?<br/>([spec-conflict: DoD-NN] marking · green only by<br/>changing a test/DoD · an uncovered DoD)"}:::decision
    P07_Classify -- "no — and not green after three fix attempts /<br/>a case that cannot be fixed / the drift limit" --> P07_Stop["Loop stops → STOP + failed-validation-NN.md<br/>(a code-level decision → 06; spec-level → a drift;<br/>the drift limit → the user decides on the spec question)"]:::doc
    P07_Classify -- "yes — a CONTENT error (even after the three attempts):<br/>the correct fix clashes with a DoD-NN,<br/>it would only be green by changing a test/DoD,<br/>or the plan covers no scenario for a DoD" --> P07_Esc["Drift: spec-/plan-drift-NN.md<br/>(awaiting approval) → incorporated in place<br/>→ as-implement-fixer on the tasks of the drift<br/>(in the PR round only a proposal — not EXHAUSTED)"]:::doc
    P07_Esc -. "after the user's approval:<br/>a full round, the counter restarts" .-> P07
    P07_Stop -. "a code-level decision: 06 continues" .-> P06

    %% Validation Pass
    P07_Check -- "PASS (Yes)" --> DocStatusKesz["status of spec.md, plan.md, tasks.md: Done"]:::doc
    DocStatusKesz --> P08

    %% Doc-sync (08): plan → mechanical execution → objective gate (NOT a self-healing subagent loop)
    P08 --> P08_Plan
    P08_Plan --> DocGen
    DocGen --> P08_Gate
    P08_Gate -. "gate failure / decision point → doc-sync-questions.md<br/>(human-driven correction, DS10)" .-> P08DS_Q(["User Input: doc-sync question / correction"]):::userInput
    P08DS_Q --> P08_Plan
    P08_Gate -- "gate green → docs-generated/ consistent" --> P09

    %% Merge (09) — a failed dev test starts a fix loop (the validating skill into dev-test/); 09 itself starts no subagent
    P09 --> P09_DocCheck
    P09_DocCheck -. "Yes → doc-sync again before the merge (DS23.2)" .-> P08
    P09_DocCheck -- "No → according to `## Review and merge` in conventions.md" --> Merge["09 — Merge and deploy test (no PR)<br/>check main (moved → synchronise + 07) + bump → confirmation (deploy · no · the deploy is skipped)<br/>→ deploy + dev-test (if the deploy is ready and the end-of-cycle dev test is yes)<br/>→ closing the roadmap on the cycle branch → merge (RD8) — no pre-merge test round"]
    P09_DocCheck -- "PR submission: yes" --> MergePR["09a create-pr → 09b merge<br/>bring in main + bump → as-validate into pr-validate/<br/>(the trial deploy through the same project hook, in the CI too)<br/>→ the provider decides on mergeability → merge<br/>(on the central path the CI goes up to the green check, the merge is up to a human)"]
    Merge -. "dev-test fails → diagnostics (diagnostics.log), without a rollback" .-> P09_Loop["self-healing loop, without intervention: as-validate into dev-test/<br/>(a full round with the plugins of the validate_scan anchor, code review, a trial deploy and<br/>a dev deploy of the bumped version; shared counter)"]:::dev
    P09_Loop -- "green → report gate, without a further deploy and question" --> Merge
    P09_Loop -. "exhausted / cannot be fixed → rollback, bump restored,<br/>failed-validation-NN.md (dev-test/)" .-> P07_Stop
    Merge -. "environment error (prerequisite, unreachable target) → no loop,<br/>bump restored, failed-validation-NN.md (dev-test/)" .-> P07_Stop
    Merge -. "after an environment error, on a re-run of 09 (with a reason)" .-> P09_Skip["skipping the dev test<br/>→ merge confirmation “without a dev test”"]
    P09_Skip --> End
    MergePR -. "stops / waits for a human → failed-validation-NN.md (pr-validate/)" .-> P07_Stop
    Merge --> End([Cycle finished])
    Merge -. "support-code cycle (VERSION_STEP=NONE): no bump,<br/>no deploy and no dev test — the merge after the commit of the trace" .-> End
    MergePR --> End
    End -. "after the merge (PR branch only)" .-> DevTest["Dev deploy + dev-test<br/>project CI/CD — outside the framework"]:::out
```

**The plugin anchors.** The diagram shows validation's `validate_scan` anchor; besides it, every phase has a `before_` and an `after_` anchor, and several phases an inner anchor too (for example `spec_review`, `analyze_scan`, `implement_check`, `doc_sync_scan`, and in 09 `before_deploy` and `after_deploy`), where the project's plugin instances run. Before the draft of `01`, `02`, `03a` / `03b` and `06` (the roadmap block, the spec, the plan, the first task) a source anchor runs too (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`), whose report is a mandatory source of the phase. Which anchor runs at which step of the phase, and what a failure leads to: [The plugin anchors by phase](full-flow.md#the-plugin-anchors-by-phase) and [Plugins — the anchor reference](plugins.md#point-reference).
