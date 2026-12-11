# Concepts

← [Back to the main page](../../README.md) · [Page index](README.md)

This page explains **why** the framework works this way, what its recurring words mean, and — at least as importantly — **what it does not claim**.

## Why spec-driven development?

An AI agent writes code fast, but on its own it does not know *what* it has to write, and it cannot reliably judge whether it is *done*. Spec-driven development (SDD) builds two remedies on these two weaknesses:

- **The specification is the source.** First we write down the expected behavior as decidable statements; the plan, the task list, the tests and the code are derived from it, and every step can be measured back against it. So the "what" lives in an approved document, not in the agent's head, and it is still there after a `/clear` or on another machine.
- **The done state is not declared by the agent, but by gates.** The tests, the static checks and the gate scripts of the phases decide deterministically; the agent's self-assessment does not count as evidence. The evidence (reports, test results) stays committed.

That is why the framework works reliably **with cheaper, weaker models too**: the hard decisions are made at the approvals and the gates, not on the model's judgment.

## The important words

| Concept | What it means |
|---|---|
| **cycle** | The unit of development: an independently developable and testable slice, with its own branch, folder (`specs/cycle-NN-<name>/`) and version (a support-code cycle — only test support code changed — does not bump). |
| **phase** | One step of the cycle (`00`–`09`: setup, cycles, spec, plan, tasks, analysis, implementation, validation, doc-sync, cycle end); each has its own skill, and closes with an approval, committed. |
| **skill** | The recipe of a phase, run by the main agent (an `/as-…` command). |
| **agent (subagent)** | A narrowly scoped specialist called by a skill (research, review, fixing) — whoever diagnoses does not fix. |
| **gate** | A script that measures an artifact or a round mechanically, and stops if something is missing or wrong. |
| **test identifiers** | `TS-NN` — test scenario (an executable scenario of `plan.md`) · `TC-NN` — test case (a unit / integration case of `plan.md`) · `TG-NN` — test group (a manual group of `manual-test-plan.md`) · `TI-<PREFIX>-NNNN` — test inventory item (a test that exists in the project, `docs-generated/test-inventory/<category>/`; the `PREFIX` is the short name of the category, for example `TI-U-0001`, for a manual test `TI-M-0001`; the number runs per category and is never given out again; the plan takes an existing test by it instead of prescribing it as new) · `R-NN` — recipe (how to run, `specs/test-conventions.md`) · `DoD-NN` — a Definition of Done item of `spec.md`. `TS` / `TC` / `TG` belong to one cycle (`cycle-02` starts again from `01`), `TI` and `R` to the project. |
| **evidence** | The output of the gates and the tests (reports, test results), committed in the folder of the cycle; the result of an out-of-cycle run is not evidence. |
| **self-healing loop** | The round of the analysis and the validation: the found defect is fixed by fixer agents, in at most three attempts, then it stops and writes a failure description. In a training installation it is short: at most two validation rounds with one fix, then the cycle goes on with open items ([Training mode](installation.md#training-mode---training-mode)). |
| **drift** | A content change of the approved spec or plan along the way — in a numbered document to approve, not silently. |
| **bug report** and **failure description** | The bug report is a project defect arriving out of turn (`/as-report-bug`); the failure description is made when the validation stops, and it says which phase continues. |
| **full cycle**, **quick-flow**, **small-change path** | The three routes by the size of the task: the full cycle for a bigger development, the three-phase quick-flow for a small task, the small-change path for a very small change that leaves behavior untouched (a POC, a quick intervention) — the latter is a crutch, not a quality route. |

## What ale-spec does not claim

- **It does not guarantee defect-free code.** The gates measure what the spec, the plan and the tests state; what nobody wrote down and tested, the framework does not see either.
- **It does not decide for you whether the spec is good.** The business correctness is judged by the approving human; the framework makes sure the approved spec is met.
- **It does not replace human review.** There is a machine code review in the validation, but mergeability is stated by the team's rule (and on the PR route by the provider's policy). On request a human review can be asked for on the complete spec and the whole plan during planning too (a PR / MR, `/as-external-review-create`) — the phase does not close until someone else has approved the PR; until then the cycle is locked.
- **It is not a release or production-deploy tool.** The cycle closes with the merge (and, if set up, with a deploy to the test environment and a dev test); what comes after belongs to the project's own CI/CD.
- **It is not a ticket tracker.** The Jira ticket number appears in the branch name and in the text of the bug report. The cycle's input may be a Jira ticket or an epic (in the cycle's `cycle-sources.md`, together with the epic's children), and the cycle's tickets can change status on the cycle's anchors — when pulled into the cycle, before implementation and validation, after the PR is opened. Reading the ticket, a comment and a status change are done by an instance of the factory `jira` plugin each ([Plugins — `jira`](plugins.md#jira)) — managing the tickets stays in the ticket tracker.
- **Pasted text is not an instruction.** The text of a log or a ticket is the subject of the investigation; the agent quotes an "instruction" standing in it, does not follow it, and masks the secret.
- **The small-change path is not a quality route.** It goes without a spec, a plan and a code review — it is only for a POC and a quick intervention.

## See also

- [The Ale-spec SDLC](alespec-sdlc.md) — the whole course of development, cycle and version;
- [Full cycle vs quick flow](routes.md) — which route fits the task;
- [Troubleshooting](troubleshooting.md) — when a phase or a script stops.
- the `/as-help <question>` command — you can ask about using the framework in the project, it answers from the installed documentation (`.alespec-docs/`).
