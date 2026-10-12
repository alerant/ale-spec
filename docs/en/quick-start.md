# Quick start

← [Back to the main page](../../README.md) · [Page index](README.md)

AleSpec is a disciplined, spec-driven development (SDD) framework for pair programming with AI agents.

## The operating principle of the framework:
* **Cycles:** development is divided into well-bounded units (cycles) that can be described with an unambiguous goal and kept easily under control. Every new cycle gets its own Git branch, and all design and logging documents of the cycle go into the `specs/cycle-NN-<cycle-name>/` folder in the project root.
* **Phases:** every cycle is broken down into strict phases that lead the process from the requirements through to implementation and merge.

## Full cycle vs quick flow:
Depending on the complexity of the task, two flows are available:
1. **Full SDD flow:** produces a detailed specification (`spec.md`), a technical plan (`plan.md`) and a task list (`tasks.md`), and runs automatic self-healing quality loops (analyze, validate, review).
2. **Lightweight flow:** for smaller changes, configurations or simple scripts. It runs in one step, without a separate phase breakdown.

## Basic commands (slash commands):
After installation you can reach the skills in the platform's chat interface by pressing the `/` character:

* **`/as-project-setup`**: project setup, can be re-run at any time. The first run is short: the framework proposes values from the repo, asks at most 6 core questions with a recommendation (git, tech stack, test stack, test execution, Sonar, static and security checks), and puts the other fields in one table of proposed values for a single approval (`all ok`, or per row). Anything not decided yet can be answered `undecided`; the phase that needs the field stops on it, and you fill it in later with `/as-project-setup <section>` (e.g. `/as-project-setup deploy`). The first run creates the `conventions.md` file.
* **`/as-add-cycles`**: adding a new development cycle to the roadmap (`roadmap.md`).
* **`/as-write-spec`**: capturing the requirements, producing the specification of a new cycle (`spec.md` + `spec-questions.md`).
* **`/as-write-code-plan`**: the **code side** of the technical implementation plan (the code sections of `plan.md` + `plan-questions.md`) — coordinates, planned changes, configuration, schema.
* **`/as-write-test-plan`**: the **test half** of the same `plan.md` — `TS-NN` scenarios, the machine-readable run table, environment preparation, test-file data sheets.
* **`/as-write-tasks`**: breaking the technical plan down into measurable tasks (`tasks.md` + `tasks-questions.md`).
* **`/as-analyze`**: cross-phase consistency check and automatic correction (spec/plan/tasks agreement).
* **`/as-implement`**: actual code development based on the task list, recording the progress in `tasks.md`.
* **`/as-validate`**: checking tests, static checks **and code review** (as-reviewer and, at the end, as-test-reviewer agent) in a single self-healing loop — with at most three fix attempts; after a successful run, the 'Done' status. An error of the approved spec or plan does not lead back to a design phase: a mechanical error is fixed in place, and a content gap becomes a drift that you approve — also when the correct fix clashes with the text of an approved `DoD-NN`, and the classification runs before the stop, so the drift comes even after the three attempts. If the loop stops (at the drift limit the open spec question is your decision), it writes a `failed-validation-NN.md` description and prints how to continue.
* **`/as-validate-quick-flow`**: the same round and loop for the simplified flow — the mandatory closing step of the quick flow.
* **`/as-doc-sync`**: synchronising the living documentation (`docs-generated/`) and the READMEs with the code changes, and maintaining `specs/test-conventions.md` (recurring test expectations and recipes).
* **`/as-merge-deploy-test`**: closing the cycle when there is no PR submission (`PR submission: no`): bringing in the main branch and the version bump → if the `Deploy status` of `conventions.md` is `ready`: deploying to the test environment and the **dev test** (on a failure first the failure diagnostics, then the rollback and a fix loop — the validation into the `dev-test/` folder, then deploy and dev test again; the first run of the deploy chain is flagged); with `not-needed` there is no deploy; with `undecided` / `needed` / `planned` the deploy and the dev test are skipped, stated, and the closing message recommends `/as-project-setup deploy` → merge with mandatory user confirmation. There is no pre-merge test round: the local `/as-validate` is the quality gate, so this route is meant for a **POC, an experimental or a single-developer project** — for more serious development the PR branch is recommended.
* **`/as-create-pr` → `/as-merge`**: the PR branch **in two steps** when there is a PR submission (`PR submission: yes`) — opening the PR, then the merge: `/as-merge` brings in the main branch, **runs the validation** into the `test-report/pr-validate/` folder (in centralized SDD in the CI, with the fix loop), and merges only after a green result.
* **After the merge on the PR route — outside the framework:** the dev deploy and the **real e2e tests** in an integrated environment are run by the **project's CI/CD**; the cycle is already closed by the merge on the PR route (without a PR the dev test is part of the framework) ([The Ale-spec SDLC](alespec-sdlc.md)).
* **`/as-cycle-status`**: checking the status of the cycles (interactive TUI or command-line status).
* **`/as-version`**: the installed ale-spec version (the release tag, or a snapshot measured from the nearest release; branch, commit) — one line.
* **`/as-brainstorm`**: exploratory ideation and joint design **before the spec** — with a persistent working file (`.as-brainstorm/`) and cheap `as-researcher` exploration; at the end it hands over to `/as-add-cycles` or `/as-quick-flow`.
* **`/as-quick-flow`**: starting the simplified (lightweight) flow for small tasks (spec → task → implementation).
* **`/as-export-doc`**: versioned PDF export from the markdown docs (together with the mermaid diagrams) into the `export/` folder — with no parameter, from `architecture.md` and `system-overview.md`.
* **`/as-manual-test-plan`**: assembling the **manual test plan** for the cycle (`manual-test-plan.md`): component startup, test data, manual call sequences (`curl` + `.http`), expected results and the location of the automated test results. Two modes: `Planned` (before implementation, based on `plan.md`) or `As-built` (after validation, verified against the code). Its prerequisite is the `PASS` status of `analyze-report.md`; it is not a phase, it does not change the cycle status, and it can be re-run at any time (it preserves the manual additions).
* **`/as-run-tests`**: **running tests outside a cycle**, per category (`unit`, `rest-e2e`, `ui` — according to the dictionary of the project). It runs from the project-level table of the `## Test execution` section of `conventions.md`, and writes into the gitignored `test-runs/<category>/<UTC-timestamp>/<env>/` tree, with a per-category `latest.json` pointer. It is not a phase, and its result is **never cycle evidence** — see [Living documentation](living-docs.md#test-runs--running-tests-outside-a-cycle-as-run-tests).

---
