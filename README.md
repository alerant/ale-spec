```text
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    █████╗ ██╗     ███████╗███████╗██████╗ ███████╗ ██████╗   ║
    ║   ██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝   ║
    ║   ███████║██║     █████╗  ███████╗██████╔╝█████╗  ██║        ║
    ║   ██╔══██║██║     ██╔══╝  ╚════██║██╔═══╝ ██╔══╝  ██║        ║
    ║   ██║  ██║███████╗███████╗███████║██║     ███████╗╚██████╗   ║
    ║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝     ╚══════╝ ╚═════╝   ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
```

**HUN version → [README-HU.md](README-HU.md)**

# Ale-spec

**Ale-spec** is a **spec-driven development (SDD)** framework for building software with AI agents. It breaks the work into independently testable **cycles**, and drives every cycle down the same disciplined path — from capturing the requirement (`spec`) through the technical design (`plan`) and the task list (`tasks`) to implementation, validation and merge.

**The specification is the source, not the by-product.** A document is not written next to the code afterwards; it is the other way round: the description of the business behaviour is what the design, the task list, the tests and finally the code are derived from — and what every step is measured back against. The process is built from two kinds of building block: **skills** (phase recipes run by the main agent) and **agents** (dedicated specialists invoked as `Task tool` subagents).

**A cycle leaves a production-ready unit behind it** — not a prototype. Tests written and executed, static analysis, code review, up-to-date system documentation and code integrated back into the main branch, all with committed evidence. The process does not end because the agent declares itself done; it ends because the **deterministic gates** are green.

> **Status: stable since `v1.0.0`; install from a tagged release.**

## What do you want to do?

| If you want… | Start with | Description |
|---|---|---|
| a new feature, a bigger development, several components | `/as-add-cycles` — a full cycle (in a new project first `/as-project-setup`) | [Full flow](docs/en/full-flow.md) |
| a small, bounded task (configuration, a simple script, a minor fix (for a bug, `/as-report-bug` first)) | `/as-quick-flow input: <the task in one sentence>` | [Simplified flow](docs/en/lightweight-flow.md) |
| a very small change that leaves behavior untouched (a POC, a quick intervention — for production code quick-flow) | `/as-small-change <the change in one sentence>` | [The small-change path](docs/en/routes.md) |
| you do not know yet what and how | `/as-brainstorm <the topic>` | [Ideation](docs/en/routes.md) |
| to report a bug | `/as-report-bug <the description of the bug>` | [The bugfix route](docs/en/full-flow.md#bugfix-route) |
| to put an urgent task before the running cycle | `/as-add-cycle-before-current <the description of the task>` | [Inserting a cycle before the running one](docs/en/full-flow.md#priority-cycle) |
| to introduce the framework into an existing codebase | `/as-project-setup`, then a small, bounded first cycle | [Existing codebase](docs/en/existing-project.md) |

## Prerequisites

- **Python 3.9 or newer** (on Windows `py -3`, `python` or `python3` will do — the installer runs them and picks the first suitable one);
- **git 2.23 or newer** (a project without version control is possible too, but then there is no branch and no commit);
- **bash 3.2+** (Linux, macOS) or **PowerShell 5.1+** (Windows) for the installer;
- the **authenticated CLI or IDE** of the chosen platform: Claude Code (`claude`), Codex CLI (`codex`), Google Antigravity CLI (`agy`, 1.2.11 or newer), Cursor Agent CLI (`cursor-agent`) or GitHub Copilot (`copilot`);
- the CLI of the git provider for the pull request and issue steps: `gh` (GitHub) or `glab` (GitLab);
- **podman** or **docker** for the container plugins (e.g. a local Sonar);
- only for the PDF export (`/as-export-doc`): `pandoc`, `xelatex` and `mermaid-filter`.

The installer checks these: without Python 3.9 it stops; a missing or too old tool of the others is a warning (with the version found, the minimum, what it is needed for and how to install it), and the installation goes on.

## Installation

```bash
git clone <the-url-of-the-alespec-repo>
cd alespec
./install.sh          # on Windows: .\install.ps1
```

The installer interactively asks for the folder of the target project (if there has been an installation on the machine, it first asks: a new project, a bulk update of the existing ones, or one project with new settings), the platform and the **two languages** (prompt language and project language), then links the skills and the agents into the configuration folder of the chosen platform. It can also be automated with flags: `./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/project`. For teaching and practice the `--training-mode` switch installs a short version of the planning, the analysis and the validation that runs in minutes, in which the model decides instead of asking (not for a real project): [Training mode](docs/en/installation.md#training-mode---training-mode).

**Supported platforms:** Google Antigravity CLI · Claude Code · Cursor (Agent CLI) · GitHub Copilot (CLI & IDE) · Codex CLI.

**The two language axes** — independently settable, and they do not have to match:

| Setting | What it determines | Default |
|---|---|---|
| **Language of the prompts** | The language of the instructions the **agent reads**. It does not affect your documents. | **English** |
| **Language of the project** | The language the **agent writes in**: `spec.md`, `plan.md`, reports, `docs-generated/` — and the language it answers you in. | **Magyar** |

> The full installation guide — the steps, the folder structure of the five platforms, the flag table of the non-interactive mode, the defence against language bleed: **[Installation](docs/en/installation.md)**; updating, uninstalling and troubleshooting: **[Updating](docs/en/upgrade.md)**. A walked-through example: **[Quick start](docs/en/quick-start.md)**.

## The seven most common commands

After installation, you can reach the skills in the platform's chat interface by typing the `/` character.

| command | what it does |
|---|---|
| `/as-project-setup` | Project setup, once at the start (can be re-run any time): a short interview with recommendations → `conventions.md`. |
| `/as-add-cycles` | Adding a new development cycle to the schedule (`roadmap.md`) — the entry of the full cycle; also starting a planned item, and abandoning an unfinished cycle (`abandon: NN`). |
| `/as-write-spec` | The specification of the cycle (`spec.md`); after it the closing messages lead from phase to phase. |
| `/as-quick-flow` | The simplified flow for small tasks (spec-plan → task list → implementation → validation). |
| `/as-small-change` | The small-change path: a very small change that leaves behavior untouched, outside a cycle, with one approval. |
| `/as-report-bug` | Recording, judging and routing a bug that arrives out of turn. |
| `/as-add-cycle-before-current` | An urgent, non-bug cycle before the running one — the running cycle and the ones behind it move back by one. |
| `/as-cycle-status` | Where the cycles stand. |

A question about how the framework works? `/as-help <question>` — it answers from the documentation installed into the project (`.alespec-docs/`, the start file is `00-START-HERE.md`), with the exact next command.

The full command list — every skill with its input and output: **[Skills and agents](docs/en/skills-and-agents.md)**.

## What makes it different

Most SDD templates give you a single, rigid "spec → plan → code" thread. Ale-spec goes further on eight counts — and the difference is not in the phases, but in **what happens when reality diverges from the plan**.

### Multi-agent architecture — whoever diagnoses does not fix

It is not a single agent working, but a **specialised team**: *diagnosticians* (read only — code review, consistency analysis, codebase exploration, documentation planning), *runners* (executing tests and static analysis, with a factual summary) and *fixers* (targeted repair of the **concrete, listed** defects, not free exploration).

The point is in the division of roles: **whoever diagnoses does not fix, and whoever fixes does not decide whether it is done.** The PASS/FAIL verdict comes from deterministic scripts, not from the model. That way "I think this will do" cannot slip across a phase boundary.

### Bilingual — two independent axes

The *language of the prompts* (the language the agent receives its instructions in) and the *language of the project* (the language the deliverable documents are written in) are **freely combinable**; all four pairings are valid. For a Hungarian team the most common is **English prompts + Hungarian documentation**: the English prompt is cheaper in tokens and weaker models follow it more accurately, while the deliverable stays Hungarian.

Both settings are decided at install time and are **wired in** to the installed prompts — no language field of any kind is written into the project. Details: [Installation](docs/en/installation.md).

### Optimised for cheap, weaker models

Task-proportional model selection on **two axes**: which model, and how much reasoning budget (effort). The most expensive tier is granted to **exactly one** point — the diagnosis of the consistency analysis — while the fixers correcting a precise defect list and the mechanical runners work at low effort, because they do not have to discover the problem.

Deterministic safety nets keep weak models on the rails: narrowed entry points, mandatory checklists, "one question at a time". Context thrift is the other half of the same thing: exploration and test execution are done by cheap, parallel helper subagents that return only a summary — the raw test log and the `git diff` never enter the model's context; the rules needed only rarely (fix mode, a drift, the check before closing) are loaded only when they are needed. **Whatever can be decided mechanically is decided by a script.** For the full allocation see [Model and effort selection](docs/en/model-selection.md).

### Full SDLC — two modes, with a single dividing line

*Isolated SDD*: everything runs on the developer's machine, including the review and the merge back. *Centralized SDD*: submitting the PR starts the CI/CD, and the **validation (with a self-healing loop) runs on a remote machine, as a machine run, up to the green check — merging the PR is up to a human**. The dividing line sits at **exactly one point**: the submission of the PR — everything before it is identical.

```mermaid
flowchart LR
    classDef loc fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef ci fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef ext fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    subgraph CICD["⚙️ CI/CD — without a human"]
        direction TB
        C1["<b>9b</b> Validation<br/>(with a fix loop,<br/>with a trial deploy)"]:::ci
        C2["<b>9b</b> Merge"]:::ci
        SONC["Code analysis on a server<br/>(sonar-remote plugin)"]:::ext
        C1 --> C2
        C2 -.-> SONC
    end

    DEV["<b>Dev deploy + dev test after the merge</b><br/><i>project CI/CD — outside the framework</i>"]:::out
    TMS["Test management<br/>system"]:::out
    DEV -.-> TMS

    subgraph LOCAL["💻 On the developer's machine"]
        direction TB
        L2["<b>2–5</b> Specification → plan → tasks<br/>→ consistency analysis"]:::loc
        L3["<b>6–7</b> Implementation · tests · code review<br/>· trial deploy"]:::loc
        L4["<b>8</b> Documentation sync"]:::loc
        L5["<b>9a</b> Opening the PR"]:::loc
        SONL["Local code analysis<br/>(sonar-local plugin)"]:::ext
        L2 --> L3 --> L4 --> L5
        L3 -.-> SONL
    end

    NOTIF["Slack / Teams notification<br/>(webhook plugin)"]:::ext

    LOCAL == "PR" ==> CICD
    CICD == "after the merge" ==> DEV
    CICD -. "failure → fixing round" .-> LOCAL
    CICD -. "after_merge anchor" .-> NOTIF
```

> **The agents of the CI branch:** on the CI branch of the centralized route all five branches can run — `claude-code`, `cursor`, `copilot`, `antigravity` (the `agy` CLI, with rule-list permissions) and the free `command`. For each of them the verdict belongs to the deterministic gates, not to the agent's exit code. Details: [CICD](docs/en/centralized-ci.md) · [Agent-specific integration](docs/en/platform-integration.md).

### Test-first — the test plan before the code

The design phase splits into two steps: first the code plan, **then the test half of the same plan** — with concrete expected results and a machine-readable run table, **still before the implementation**.

It has three consequences. The acceptance criterion and the test **live wired together**, through a machine gate, in both directions. **The code adapts to the contract, never the other way round**: the fixing loop may not weaken a test to make it green — a deterministic check defends this, and if something could only be resolved by changing the contract, the process **escalates upwards**, in front of a human. And the **illusory green is ruled out**: "zero tests executed" is a FAIL, a *skipped* test is not evidence, and an empty test body is hunted by a separate check.

### Continuous documentation and test maintenance

Not a closing chore, but **a separate phase in every cycle**: living, "as-built" system documentation behind an objective consistency gate, a living test register (how the stack starts, which call, which test user) and a full test inventory that a machine gate compares against the test files actually present in the repository.

The documentation separately records the **deviations of the implemented system from the design intent** (design drift), so it does not go stale silently. **A year later you can still say what the system does, and what proves that it works.** Details: [docs-generated/ — living documentation](docs/en/living-docs.md).

### A deterministic machine — the verdict comes from scripts

The framework installs **scripts** alongside the prompts, and at the phase boundaries it is these that pronounce PASS/FAIL: quality gates (cross-phase consistency, acceptance criterion ↔ evidence, report artifacts, documentation consistency, test inventory), running and evaluation (tests from the machine-readable table of the plan, the verdict of the plugins at the `validate_scan` anchor (by default `sonar-local`), round log and failure counters), defences (catching a modification of the tested contract, tests without substance) and helper tooling (cycle status, out-of-cycle runs, PDF export, worktrees).

**62 Python files are installed** into the target project (45 standalone scripts — among them `phase-commit.py`, which closes a phase in one call, `phase-close.py`, which writes the tail of the closing message, `external-review-check.py`, which measures the external review of a spec / plan, and `plugin-run.py`, which runs the plugin instances of an anchor —, 16 shared modules, among them `plugin_loader`, which loads the plugins, `alespec_plugin`, the one module a plugin may import, and `alespec_cli` with its command modules — the project's command line, `./alespec` (`help`, `plugin`, `setup-engine`, `doctor`, `secrets`, `test`, `agent`), which the installer reaches through the `alespec` / `alespec.ps1` wrapper in the project root —, and the `run.py` of the `sonar-local` plugin), next to them two data files generated at installation (`lang-keys.json`, `phase-close-links.json`), the two schemas of the plugin contract and the code of the plugins installed by default (`plugins/`: `sonar-local`, `mcp`, `agent`); the other factory plugins of the fourteen (among them `jira`, `confluence-docbridge` and `knowledge-base`) are installed with `install-plugin`, and a project uses them through instances set up with `./alespec plugin setup <code>` ([Plugins](docs/en/plugins.md)); the remaining scripts of the repository are maintainer tools that do not ship. Together they are what makes the process rest on something other than the model's self-assessment.

### Fitting into the team's tooling

An interactive installer for **five platforms**, with project-level customisation: the framework adapts to the conventions of the project, not the other way round. The closing phases can be wired into CI/CD through a uniform, platform-independent entry point, **taking the verdict from the deterministic gates**.

Notification over **Slack, Teams, Jira or your own command** — as plugin instances at the `after` anchors of the closing phases (`webhook`, `jira`, `command`), if the project sets them up; the secret goes in an environment variable or in `.alespec-secrets/`, never into a committed file or as a command-line parameter. With the **Atlassian setup** the framework reads the company knowledge base and the project's documents from Confluence, a cycle's input can be a Jira issue or epic whose issues it moves along the cycle's anchors, and it publishes the generated documents to Confluence ([Recipe: Atlassian setup](docs/en/plugins.md#atlassian-setup)). A **test management system** (e.g. TestDino) is not part of the framework: it runs in the project's CI, outside the cycle, because an external service must never become a precondition of the cycle running — the official evidence remains the report committed into version control.

## The process

```mermaid
flowchart TD
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    Start(["Starting the project / a new cycle"]):::start
    P0["<b>0. Project setup</b><br/>conventions, tech stack, quality gates"]:::setup
    P1["<b>1. Cycles</b><br/>roadmap, cycle split, dependencies"]:::setup
    P2["<b>2. Specification</b><br/>business behaviour, acceptance criteria"]:::design
    P3["<b>3. Plan — two steps</b><br/>3a code plan &nbsp;+&nbsp; 3b test plan"]:::design
    P4["<b>4. Task list</b><br/>measurable, broken-down tasks"]:::design
    P5["<b>5. Consistency analysis</b><br/>spec ↔ plan ↔ tasks"]:::design
    P6["<b>6. Implementation</b><br/>code + progress tracking"]:::dev
    P7["<b>7. Validation and code review</b><br/>tests · static analysis · review<br/>· trial deploy"]:::dev
    P8["<b>8. Documentation sync</b><br/>as-built system description, changelog"]:::doc

    P9["<b>9. Merge, deploy, dev test</b><br/><i>isolated SDD</i> — on the developer's machine,<br/>with a self-healing loop on a dev test failure"]:::review
    P9a["<b>9a. Opening the PR</b><br/><i>centralized SDD</i>"]:::review
    P9b["<b>9b. Merge — the PR round</b><br/>validation with a fix loop, machine run in the CI/CD"]:::review
    End(["Cycle closed"]):::start
    DEV["<b>Dev deploy + dev test</b><br/><i>on the PR branch after the merge:<br/>project CI/CD — outside the framework</i>"]:::out

    Start --> P0 --> P1 --> P2 --> P3 --> P4 --> P5
    P5 -. "divergence → self-healing loop" .-> P2
    P5 --> P6 --> P7
    P7 -. "failure or review finding → self-healing loop" .-> P6
    P7 --> P8
    P8 -- "isolated SDD (no PR)" --> P9
    P8 -- "centralized SDD (PR required)" --> P9a
    P9 --> End
    P9a --> P9b --> End
    End -. "after the merge (PR branch)" .-> DEV

    P9  -. "the loop stops → description → fixing round" .-> P6
    P9b -. "the loop stops → description → fixing round" .-> P6
```

| phase | what happens | what it leaves behind |
|---|---|---|
| **0. Project setup** *(runs once)* | Together with the developer we record the conventions of the project: tech stack, test structure, reporting expectations, git and merge strategy, quality thresholds. | `conventions.md` |
| **1. Cycles** | The requirement is broken into independently deliverable cycles, with dependencies and acceptance criteria. | `roadmap.md` |
| **2. Specification** | **Business behaviour only** — what the system should do, and when we call it done. It designs no implementation. | `spec.md` |
| **3a. Code plan** | The plan of the technical implementation: affected components, planned changes, configuration, data schema. | the code half of `plan.md` |
| **3b. Test plan** | The test half of the same plan: test scenarios, machine-readable run table, environment preparation, specification coverage. | the test half of `plan.md` |
| **4. Task list** | Breaking the plan down into measurable tasks. It adds nothing new. | `tasks.md` |
| **5. Consistency analysis** | Cross-check: do the specification, the plan and the tasks **talk about the same thing**? On a divergence a self-healing loop starts. | analysis report + fix list |
| **6. Implementation** | Writing the code from the plan and the task list, tracking the progress. | code + a ticked task list |
| **7. Validation and code review** | Fast tests → static analysis (the plugins of the `validate_scan` anchor — by default Sonar in a local container, `sonar-local` — + AI code review) → heavy tests and regression (for a deployable project also the `package-smoke`: does the built package start with the deployment configuration) → if the cycle affects deployment, and the plan decides so, a trial deploy (the project's hook deploys into a trial target, smoke-tests and tears down), and, if the project asks for it, a dev deploy and dev test on the shared dev environment → checking the acceptance criteria. On a failure a self-healing loop, with fixed stopping limits. An error of the approved spec or plan does not lead back to a design phase: the validation fixes a mechanical error in place, and a content gap becomes an approved drift. | validation report + code review |
| **8. Documentation sync** | Keeping the living system documentation current with the code that was actually built: behaviour description, architecture, changelog, component descriptions. | `docs-generated/` |
| **9. Merge** | The integration back. In isolated mode on the developer's machine, in one step (version bump → deploy and dev test, if the deploy is `ready` and the `End-of-cycle dev test` is `yes` — by default `no`, then these run outside the cycle —, with a self-healing loop without intervention, with the code analyzer and the code review, on a failure → merge); in centralized mode PR opening (9a) → the PR round (9b: validation with a self-healing loop → green check), in the CI/CD; a human merges the PR. | merged branch / PR + closed roadmap |
| *After the merge — outside the framework* | On the PR branch the real dev deploy and the dev test in an integrated environment (without a PR this is part of step 9, if the project asks for it), test management, tagging and release: the **project's CI/CD** does these, alespec gives no skill or script for them ([The Ale-spec SDLC](docs/en/alespec-sdlc.md)). | — |

The detailed description of the phases: [The full alespec flow](docs/en/full-flow.md) · [The self-healing loops](docs/en/self-healing-loops.md) · [The detailed process diagram](docs/en/process-diagram.md).

## Where we test

The process checks at **two points**, and the two **prove different things** — which is why neither replaces the other. A third check, the dev test, is part of the cycle end without a PR (if the project says `End-of-cycle dev test: yes`), otherwise and on the PR branch it lives **outside the framework**, in the project's CI/CD.

```mermaid
flowchart LR
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef fb fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    V1["<b>1. Validation</b><br/>on the developer's machine<br/>unit + local component tests<br/><i>proves: what was built is<br/>what the specification asked for</i>"]:::dev
    V2["<b>2. Post-merge test</b><br/>locally OR in the CI/CD<br/>unit + static analysis +<br/>containerised component tests<br/><i>proves: it is correct merged<br/>with the master branch too</i>"]:::dev
    V3["<b>Dev test</b> — without a PR before the merge (9),<br/>with a PR after the merge, in the project's CI/CD<br/><i>proves: it works in an<br/>integrated environment too</i>"]:::out
    FB(["<b>Feedback</b><br/>report into the cycle folder and branch ·<br/>notification (webhook plugin) ·<br/>optionally an automatic fixing round"]):::fb

    IMP["<b>Implementation + validation</b><br/>fixing round"]:::dev

    V1 --> V2 -. "merge" .-> V3
    V1 -. "failure" .-> FB
    V2 -. "failure" .-> FB
    FB -. "back to fixing" .-> IMP
    IMP -. "again" .-> V1
```

**Validation** runs on the developer's machine, on their own branch: unit and local component tests, static analysis and code review; if the cycle affects deployment, and its plan decides `yes` on the trial (the User decides it when the plan is written), the full round ends with a trial deploy — the project's hook (`.alespec-hooks/sandbox.sh`) deploys the cycle's instance into a trial target (a sandbox or a local cluster), smoke-tests it and tears it down, without touching the shared dev environment; if the project asks for it, it then also deploys onto the shared dev environment and runs the dev test there (from the developer's machine, on the PR route too). It proves that **what was built is what the specification asked for** — measured against the acceptance criteria, not in general.

**The PR round** is the gate **before** the code reaches the main branch on the PR route: we bring the main branch into the cycle branch and run the same validation on the *combined* state, the trial deploy through the same hook, regardless of the plan's decision (skippable if the local green round covers the same code — for a cycle that affects deployment only if the local trial deploy ran). It proves that the work is **correct merged with the main branch too** — this is the class of failure that a green test on an isolated branch never sees. On the PR-less route the local validation is the quality gate, so there is no pre-merge test round.

The result of both rounds goes into the cycle folder as a report, and a failure writes a description — and sends a notification if the project set up a `webhook` or `command` instance at the `after` anchors. **The dev test** — real end-to-end tests in an integrated environment, after a deployment, only against the deployed instance (no local test may run in it) — proves that the system **works together with its real dependencies too**; without a PR, with `End-of-cycle dev test: yes`, `/as-merge-deploy-test` runs it before the merge — first checking that the validation ran on today's main branch (if the main branch moved, it sends you to the synchronisation and the re-validation) —, and on a failure fixes it with a self-running loop, without intervention (the round of the validation runs with the code analyzer and the code review again, makes a trial deploy of the bumped version, deploys onto the dev environment and runs the dev test; after the green loop there is no further question — [the dev-test loop of the cycle end](docs/en/self-healing-loops.md#dev-test-loop)); with a PR (and by default without a PR too) it runs **outside the cycle, in the project's CI/CD or by hand** ([The Ale-spec SDLC](docs/en/alespec-sdlc.md)).

## Full cycle vs quick flow

The weight of the task decides which route fits it. The **full flow** (00–09) is for larger, more complex developments, with separate `spec.md` → `plan.md` → `tasks.md` documents and quality gates; the **simplified flow** is for tasks solvable in 3-4 steps, with a single `spec-plan.md` → `tasks.md` → implementation recipe.

| Characteristic | Simplified flow | Full alespec flow |
|---|---|---|
| Typical task | configuration, simple script, minor fix (for a bug, `/as-report-bug` first) | new feature, several components, complex logic |
| Size | solvable in 3-4 steps | self-contained, vertically sliceable cycle(s) |
| Documents | `spec-plan.md` + `tasks.md` (both with a status field) | `spec.md` + `plan.md` + `tasks.md` |
| Quality gates | inline + optional agents | `analyze` / `validate` / `doc-sync` / `review` loops |
| Entry point | `/as-quick-flow` | `/as-project-setup` / `/as-add-cycles` |

The two routes are **interchangeable mid-flight**: if during the simplified flow it turns out that the task outgrows it, the skill stops the work and redirects to the full process — and the other way round as well. In front of both sits the shared antechamber, `/as-brainstorm`, for when the question is not yet the size, but **what and how** we want at all.

**The small-change path** (`/as-small-change`) is not a third quality route, but a crutch for a POC and a quick intervention: really only for a very small change that leaves behavior untouched (e.g. a config map). It goes outside a cycle — without a spec, a plan and a code review, with one paragraph of plan, a size guard measured by a script (by default 3 files / 30 lines, without a test file), the fast tests and static checks, one approval, on an own short branch; what is not small it rejects before writing code, and recommends quick-flow or a full cycle. Production code belongs to quick-flow or a full cycle.

Details: [Full cycle vs quick flow](docs/en/routes.md) · [Simplified flow](docs/en/lightweight-flow.md).

## What this means in practice

- **Predictable quality.** Closing every phase is bound to a machine gate; the AI cannot declare itself done.
- **An auditable trail.** From the requirement to the test evidence every step lives in a committed document — afterwards you can answer why a decision was made, and what proves that it works.
- **Interruptible work.** The state is on disk, not in the memory of a conversation: after a `/clear`, a crash or a return days later the process continues from where it stopped.
- **Controlled cost.** The expensive model is used only where it is genuinely needed — the larger part of the work runs on a cheap model, at low effort.
- **It fits the existing processes.** PR-based review, a protected main branch, CI/CD, a code analyzer (Sonar by default — locally or on your server — or another factory plugin), an integrated test environment, Slack/Teams notification and Jira (as plugins), test management — the framework **fits into these, it does not come instead of them**.

## Documentation

The detailed description lives one topic per page in the [`docs/en/`](docs/en/README.md) tree (in Hungarian: [`docs/hu/`](docs/hu/README.md), with the same file names).

| page | what it answers |
|---|---|
| **Getting started** | |
| [Quick start](docs/en/quick-start.md) | One whole cycle walked through on a small example: per step the command, the file made and the closing message — plus a small change and a bug report. |
| [Installation](docs/en/installation.md) | The full install: the steps, the five supported platforms, the two language axes, and what lands in the project. |
| [Existing codebase](docs/en/existing-project.md) | Introducing ale-spec into a working codebase: the setup from the code, the bounded first cycle, the first take of the documentation, and what not to do first. |
| **Understanding** | |
| [Concepts](docs/en/concepts.md) | Why spec-driven development, the important words in one table, and what the framework does not claim. |
| [The Ale-spec SDLC](docs/en/alespec-sdlc.md) | How development actually runs: cycles and versions, roll-forward and in-app versioning, the bugfix route, and where the framework ends. |
| [Full cycle vs quick flow](docs/en/routes.md) | Which route fits the task — the decision table, the small-change path, and the `/as-brainstorm` antechamber before either one. |
| **The process** | |
| [The full alespec flow (00–09)](docs/en/full-flow.md) | The many-phase route: the high-level diagram, the test points, and an example prompt flow through one cycle. |
| [Simplified (lightweight) flow](docs/en/lightweight-flow.md) | The three-phase route: flowchart, loop breakers, optional agents, starter prompt. |
| [The self-healing loops](docs/en/self-healing-loops.md) | The `05-analyze` and `07-validate` loops in detail, plus the conventions they share. |
| [The artifact files of a cycle](docs/en/cycle-artifacts.md) | What a cycle leaves behind, the handover between phases, the tables of `plan.md`, question handling, and the `Done` status lifecycle. |
| [Quality gates, decision log and review](docs/en/quality-gates.md) | The code analysis (the plugins of the `validate_scan` anchor), the decision log, the validation report, and the as-reviewer agent. |
| [docs-generated/ — living documentation](docs/en/living-docs.md) | The living system documentation, the test conventions, the PDF export, and out-of-cycle test runs. |
| **Setup and integration** | |
| [conventions.md — Project conventions](docs/en/conventions.md) | The project conventions file, the branching strategy, worktrees, and the phase-closing commit. |
| [Automatic selection of models and effort levels](docs/en/model-selection.md) | Which step runs on which model at which effort, and how `models.json` controls it. |
| [Plugins](docs/en/plugins.md) | How a plugin is built (the anchors and the reference of all 39 anchors, the input and the answer), code and instance, instancing with `/as-project-setup`, a new plugin — and the fourteen factory plugins (Sonar, `gitleaks`, `trivy-fs`, `zap`, `testmo`, `confluence-docbridge` and `knowledge-base` among them). |
| [CICD in ale-spec](docs/en/centralized-ci.md) | The machine round after the PR is submitted: the chain, the `.ci/` entry points, the provider setup, the secrets and troubleshooting. |
| [Agent-specific integration](docs/en/platform-integration.md) | The platform limits: running commands in subagents, Antigravity CLI, Codex CLI. |
| **Reference** | |
| [Skills, agents and the frontmatter schema](docs/en/skills-and-agents.md) | The skill index, the agent index, and the frontmatter every prompt file carries. |
| [The detailed process diagram](docs/en/process-diagram.md) | The full process diagram of phases 00–09 in one picture. |
| **Operations** | |
| [Updating, uninstalling, troubleshooting](docs/en/upgrade.md) | What a reinstall does with modified and conflicting files, how to uninstall or switch platforms, and what to do when the installer stops. |
| [Troubleshooting](docs/en/troubleshooting.md) | When a phase or a script stops: symptom → cause → action, and the glossary of the identifiers seen in script output. |
