# Quick start

← [Back to the main page](../../README.md) · [Page index](README.md)

This page **walks one whole cycle through on a small example**, step by step: what you type, which file is made, and what the step closes with. The example is the project of the framework's own test suite — `textkit`, a tiny Python library without dependencies (`src/textkit/`, with `unittest`) —, and the cycle is a new `slugify(text)` function. The closing messages come from a real run (Claude Code, English prompt and project language); commit identifiers are shown as `<sha>`, and of the longer messages only the end is shown.

**One rule throughout:** every step ends with a **closing message** whose end is always the same — the commit, the link of the next step's description, the `/clear` request and **the next command, in a copyable form**. So you do not have to keep the route between the phases in your head: the framework gives the command.

## Installation

```bash
git clone <the-url-of-the-alespec-repo>
cd alespec
./install.sh --platform claude --prompt-lang en --project-lang en --path ~/textkit
```

**Made:** in the project `.claude/skills/as-*/`, `.claude/agents/`, `.claude/scripts/` (the framework's scripts), an `alespec-install.json`, and `.alespec-docs/` — this documentation, in the language of the project; its start file is `.alespec-docs/00-START-HERE.md`. A question about the framework? `/as-help <question>` — it answers from this folder. The command line is in the project root too: `./alespec help` (on Windows `.\alespec.ps1 help`) lists its commands — for example `./alespec doctor`, the state of the installation. The prerequisites and the other platforms: [Installation](installation.md).

### A training installation (`--training-mode`)

For teaching and practice: with the `--training-mode` switch the planning (`/as-write-spec`, `/as-write-code-plan`, `/as-write-test-plan`, `/as-write-tasks`, `/as-quick-flow`), the analysis (`/as-analyze`) and the two validations (`/as-validate`, `/as-validate-quick-flow`) are installed in a **short version that runs in minutes** — in the planning the model decides instead of asking and lists its decisions in the closing message; two analyses with one fixing step, and at most two validation rounds with one fix, after them on with open items too; the commands are the same.

```bash
./install.sh --platform claude --prompt-lang en --project-lang en --path ~/textkit --training-mode
```

**Not for a real project:** this red warning goes to the top of every cycle file, of `specs/roadmap.md` and of `conventions.md`:

```markdown
> [!CAUTION]
> ❗ **TRAINING MODE — DO NOT USE IN PRODUCTION.** This file was made in a framework installed with `--training-mode`: the analysis and the validation are shortened: the validation runs at most two rounds with one fix, and it may go on with open items.
```

It works with the isolated cycle end, and with the centralized one only rule-based (`--ci-agent none`); for the full version reinstall without the switch (`--force`). The details: [Training mode](installation.md#training-mode---training-mode).

### PR-based closing in isolated mode

If at the end of the cycle you submit a PR, and the PR is processed by the project's own CI (by its own rules, not by the framework), the **isolated** cycle end is enough — the `.ci/` folder and the CI agent are not needed for it:

```bash
./install.sh --platform claude --prompt-lang en --project-lang en --path ~/textkit \
             --sdd-mode isolated --git-provider github      # or: --git-provider gitlab
```

Answer `yes` to the cycle-end question of `/as-project-setup` ("Is there a PR submission?") → `PR submission: yes` goes into the `## Review and merge` section of `conventions.md`. At the end of the cycle two steps come instead of `/as-merge-deploy-test`: `/as-create-pr` (it opens the PR from the developer's machine, `gh pr create` / `glab mr create`), then after the green CI and the approval `/as-merge` — or, if the PR is merged on the provider's web page, `/as-finish-pr` after the merge. It also works together with the training mode (`--training-mode`).

## Project setup

```
/as-project-setup
```

The framework proposes from the files of the repo (here: Python, `unittest`, the test command), the setup engine asks, the model recommends; after the core questions it asks for the prerequisites of the cycles (architecture, references, test conventions), and asks for the other settings in one table to approve (`all ok`). The probes — a trial run of the test command, the check of the table — run after the approval.

In an empty project the first question is whether you want to set up document-management plugins first (the LLD / HLD in Confluence, the company knowledge base, Jira). Here `no` (the documents of textkit are in the repo); if the LLD stands in Confluence, `yes` — then the plugins are made first, and the second `/as-project-setup` already proposes from the LLD ([In an empty project the plugins first](plugins.md#empty-project)).

**Made:** `conventions.md` (the conventions of the project — with the architecture and the collected project documents), `specs/test-conventions.md` (the test conventions; all three are the prerequisite of the cycles, "not provided yet" is possible too), `VERSION` (`0.1.0`), `.alespec-env/`; the `feature/project-setup` branch merges into `main` (in a PR project the closing message gives `/as-create-pr`: the setup also gets to the main branch with a PR).

```text
The project conventions are recorded. Cycle management can begin.

The commit of the phase: `<sha>` — Merge feature/project-setup: 00-project-setup
The description of `/as-add-cycles`: https://…/docs/en/skills-and-agents.md#as-add-cycles
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-add-cycles
```

## Adding a cycle

```
/as-add-cycles
```

You say what you want (*"`textkit` should get a `slugify` function for URL-friendly slugs"*); the framework splits it into a cycle, and opens the cycle's branch.

**Made:** `specs/roadmap.md`, `specs/cycle-01-slugify/` (with a `cycle-design-input.md` you may fill in), the branch: `feature/cycle-01-slugify`.

```text
The commit of the phase: `<sha>` — cycle-01: 01-cycles
The description of `/as-write-spec`: https://…/docs/en/skills-and-agents.md#as-write-spec
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-write-spec input: @specs/roadmap.md, cycle: cycle-01-slugify
```

## Specification

```
/as-write-spec input: @specs/roadmap.md, cycle: cycle-01-slugify
```

The spec describes the behavior in decidable statements: examples (`"Hello, World!"` → `"hello-world"`), test cases, acceptance criteria (`DoD-NN`), each with its evidence. If something is open, you get at most five questions in a round, each with a proposal (`all ok` = every proposal accepted); the small things stand in the spec with a proposed default, as assumptions to approve.

**Made:** `spec.md` (`Ready for planning`), `spec-questions.md`.

**Optional external review:** instead of the confirmation you can ask a colleague for a PR (on GitLab an MR) on the complete spec — `/as-external-review-create`; while the round lasts, the cycle is locked: `/as-external-review-process` processes the colleague's comments and approval, and after the approval it merges the PR and closes the phase ([The files of a cycle](cycle-artifacts.md)). The same can be requested for the plan as a whole, at the end of the test plan.

```text
The spec is done. We can continue with step 3 (plan).

The commit of the phase: `<sha>` — cycle-01: 02-spec
The description of `/as-write-code-plan`: https://…/docs/en/skills-and-agents.md#as-write-code-plan
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-write-code-plan input: @specs/cycle-01-slugify/spec.md, cycle: cycle-01-slugify
```

## The code side and the test side of the plan

```
/as-write-code-plan input: @specs/cycle-01-slugify/spec.md, cycle: cycle-01-slugify
```

Then with the command of the closing message:

```
/as-write-test-plan input: @specs/cycle-01-slugify/plan.md
```

Into the same `plan.md` first the code side goes (which file, what changes, why), then the test side (scenarios, the machine run table, the datasheet of the test files). Both are closed by the machine gate.

**Made:** `plan.md` (`Ready for tasks`), `plan-questions.md`.

```text
ANALYZE-GATE: 0 Must fix, 0 Nice to have

The plan is done. We can continue with step 4 (tasks): plan.md
…
/as-write-tasks input: @specs/cycle-01-slugify/plan.md
```

## Task list and analysis

```
/as-write-tasks input: @specs/cycle-01-slugify/plan.md
```

The plan breaks into measurable tasks: first the red test (`[RED]`), then the code (`[GREEN]`), then a separate check step per test (what the markers mean, with examples: [The markers of `tasks.md` — TDD](cycle-artifacts.md#the-markers-of-tasksmd--tdd)). Then the analysis (`/as-analyze`) measures the spec, the plan and the task list against each other; a found error is fixed by the fixer agents, and about an item that needs a decision it asks in one question, with a recommendation. In a [training installation](installation.md#training-mode---training-mode) the model decides about the suggestions, two analyses run, with one fixing step, without a re-analysis (after a fix with a short closing check).

```
/as-analyze input: @specs/cycle-01-slugify
```

**Made:** `tasks.md` (`Ready for implementation`), `analyze/analyze-report.md` (`PASS`).

```text
The commit of the phase: `<sha>` — cycle-01: 05-analyze
The description of `/as-implement`: https://…/docs/en/skills-and-agents.md#as-implement
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-implement input: @specs/cycle-01-slugify/tasks.md
```

## Implementation

```
/as-implement input: @specs/cycle-01-slugify/tasks.md
```

The tasks in order, committed task by task; the red test has to be really red before the code is made.

**Made:** `slugify` in `src/textkit/__init__.py`, the tests in `tests/test_textkit.py`, the log in `test-report/implement/check-log.md`; `tasks.md` is `Ready for validation`.

```text
The implementation is done: `slugify` went into `src/textkit/__init__.py`, the seven new unit tests into `tests/test_textkit.py`. Test `T001` was really red first (ImportError). The whole suite is green: 11 tests run, 0 failed.
…
/as-validate input: @specs/cycle-01-slugify
```

## Validation

```
/as-validate input: @specs/cycle-01-slugify
```

Fast tests, static checks, code review, heavy tests and the DoD gate in one self-healing round, with at most three fix attempts. At the end of the green round an agent reviews the tests too. In a training installation at most two rounds run, with one fix, without a test review and a deploy — a script runs the machine part of a round, in about ten minutes in all; after round 2 the cycle goes on with the items left open too.

**Made:** `test-report/validate/validation-report.md`, a `round-NN/` per round (review, results); the spec, the plan and the task list are `Done`.

```text
The commit of the phase: `<sha>` — cycle-01: 07-validate
The description of `/as-doc-sync`: https://…/docs/en/skills-and-agents.md#as-doc-sync
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-doc-sync input: @specs/cycle-01-slugify
```

## Documentation sync

```
/as-doc-sync input: @specs/cycle-01-slugify
```

In the first cycle the `docs-generated/` folder is born now: the framework asks in one question whether to describe the whole system from the code, or only the cycle (for an existing codebase the first is the recommendation — see [Existing codebase](existing-project.md)).

**Made:** `docs-generated/` (`system-overview.md`, `architecture.md`, `CHANGELOG.md`, the folder index), and if there is a recurring test expectation, `specs/test-conventions.md`.

```text
The documentation is in sync with the implemented system, the consistency gate is green. We can continue with step 9: review & merge (09).
…
/as-merge-deploy-test input: @specs/cycle-01-slugify
```

## Merge

```
/as-merge-deploy-test input: @specs/cycle-01-slugify
```

In a project without PRs (this example) the cycle end checks that the validation ran on today's main branch (if the main branch moved, it stops and gives the commands of the synchronisation and the re-validation), bumps the version (`0.1.0` → `0.2.0`), closes the roadmap entry on the cycle branch, and merges after a confirmation — with a secrets check before every commit; if a deployment is set up (`Deploy status: ready`) and the project also asks for the end-of-cycle dev test (`End-of-cycle dev test: yes`), before that it deploys to the test environment and runs a dev test — by default this happens outside the cycle, on CI or by hand. In a PR project on the isolated route two steps: `/as-create-pr`, then `/as-merge`; on the centralized route after `/as-create-pr` the CI runs the PR round, and after the green check you merge the PR, then `/as-finish-pr` closes the cycle on your machine. The PR-based closing in isolated mode: see the example of [Installation](#installation).

**Made:** `VERSION` `0.2.0`, a `✅` on the roadmap, the cycle on `main`.

```text
The commit of the phase: `<sha>` — cycle-01: 09-merge - slugify
The description of `/as-add-cycles`: https://…/docs/en/skills-and-agents.md#as-add-cycles
Before starting the next step, be sure to run a `/clear` command to empty the context, then use this command:
/as-add-cycles
```

## A small change

A very small change that leaves behavior untouched (a POC, a quick intervention) needs no cycle — but **production code belongs to quick-flow or a full cycle**:

```
/as-small-change in the README the requirement "Python 3.10+" should read "Python 3.9+"
```

One paragraph of plan, the change, the size guard, the fast tests, one approval, then an own short branch, a commit and a fast-forward onto `main`:

```text
Merged into `main` with a fast-forward; the branch (`feature/small-change-readme-python-39`) deleted. No push.
The commit of the phase: `<sha>` — small-change: README — Python 3.9+ requirement
The description of `/as-small-change`: https://…/docs/en/skills-and-agents.md#as-small-change
The small change is on the main branch (fast-forward, without a push). There is no next step — if it went into production code, first `/as-quick-flow` or a full cycle.
```

If the change is too big, the size guard stops, the change stays in the working tree, and the closing message gives the quick-flow command:

```text
The change measured against `main`: 1 files, 52 lines (added + deleted); the limit of the small-change path: 3 files / 30 lines.
STOP: the change does not fit the small-change path. No commit, the change stays in the working tree. Recommendation: the quick-flow (a small, bounded task, with a spec-plan and validation):
/as-quick-flow input: <the description>
```

## A bug report

```
/as-report-bug slugify("Café au lait") returns "caf-au-lait"; I expected "cafe-au-lait"
```

The framework collects the bug material, looks at the code and the spec with a research agent, and gives a **verdict**. Here the spec prescribes exactly this behavior, so it is "not a bug": the bug report goes closed into the folder of the cycle, the running cycle is not suspended.

**Made:** `specs/cycle-01-slugify/bugfix-01/bug-report.md` (`Closed — not a bug`).

```text
The report is not a bug (expected behavior): the spec prescribes that a non-ASCII letter is a separator, and explicitly excludes transliterating to ASCII (`é` → `e`): `specs/cycle-01-slugify/spec.md` lines 33 and 50, and DoD-05 at line 120.
…
The commit of the phase: `<sha>` — cycle-01: report-bug 01
```

For a real bug the framework recommends by the phase of the running cycle: the bug report becomes part of the cycle, or a separate bugfix cycle starts, suspending the running one. Details: [The bugfix route](full-flow.md#bugfix-route).

## Further

- the detailed, phase-by-phase description: [Full alespec flow](full-flow.md);
- which route fits the task: [Full cycle vs quick flow](routes.md);
- if a step stops: [Troubleshooting](troubleshooting.md);
- every command: [Skills, agents and the frontmatter schema](skills-and-agents.md).
