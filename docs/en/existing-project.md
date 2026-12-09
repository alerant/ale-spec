# Existing codebase

← [Back to the main page](../../README.md) · [Page index](README.md)

This page is about how to introduce ale-spec into an **existing codebase that already works** — where the code has lived for years, but there is no spec, roadmap or generated system documentation yet. The framework works the same way as in a new project; you have to think differently at three points: at the setup, when choosing the first cycle and at the first take of the documentation.

## Setup from the existing code

The short setup of `/as-project-setup` **proposes from the files of the repo**: it reads the tech stack, the test framework, the test command, the static checks from the build files (`pom.xml`, `package.json`, `pyproject.toml`, `*.csproj`), the CI files (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`) and the package manager, and from them it also recommends the checks of the validation (for example the key of an existing `sonar-project.properties` for the Sonar instance, a lint command for a `command` instance). Sonar is part of the validation by default: `/as-project-setup` creates the `01-sonar-local` plugin instance without a question; if the team already has a Sonar server, a `sonar-remote` instance is the better choice ([Plugins](plugins.md#sonar-remote)). Every core question (five) comes with a proposal — in an existing codebase they mostly only ask for a confirmation. The other fields come in one table of proposed values, with one approval; what you cannot decide now may stay `undecided`, and can be filled in later (`/as-project-setup <section>`). The deploy is off by default (`not-needed — <reason>`, `End-of-cycle dev test: no`) even if the repository has deploy files (`deploy/`, `k8s/`, `helm/` …) — the reason of the recommendation names them; `/as-project-setup deploy` can turn it on later.

**What to watch:**
- the **test run table** should hold the *real* command of the existing test suite (the one the CI runs too), with a machine reporter (`junit.xml`) — every later validation builds on it;
- the globs of the **test file locations** describe where the existing tests are; the test inventory is made from them at the first take of the documentation;
- the **main branch** and the **branch-name template** should be the team's current practice (if the Jira ticket number is part of the branch name, the `<jira>` placeholder goes into the template — its value is the main key of the cycle's Jira input);
- the company knowledge base and the Confluence target of the generated documents can be added to the **project references** too (`/as-project-setup references`; if not needed: `none — <reason>`).

## The first cycle: small and bounded

The first cycle is where the framework and the codebase "get acquainted": the spec, the plan and the tests meet the existing code for the first time. Choose **a well-bounded task with a small surface** for it — a new endpoint, a validation rule, a smaller feature in one component —, whose behavior can be described in one or two sentences, and proved with one or two tests.

```
/as-add-cycles
```

`01` adds this one cycle to the roadmap; `02` works from the code and the conversation when writing the spec (the system documentation does not exist yet). The planning explores the existing code too — a cheap research agent finds the affected files —, so the plan fits the real code.

If the task is even smaller: for a small, bounded fix `/as-quick-flow`, for a very small change that leaves behavior untouched (for example a config map) `/as-small-change` is a good entry too — the latter is for a POC and a quick intervention, not for production code.

## The first take of the documentation: the whole system or only the cycle

Phase `08` (doc-sync) of the first cycle puts the `docs-generated/` folder together for the first time. At that point it asks **in one question, with a recommendation**, what to describe:

- **the whole system from the code** — the planner agent walks the codebase too (entry points, components, configuration, build and CI files), and describes every component of the system; the plan is bigger, so you approve it per capability;
- **only the cycle** — the documentation describes now only what the cycles of the roadmap describe; the rest of the system is stated as "not described yet".

In an existing codebase **the first one is the recommendation**, because here the roadmap describes a single cycle, the rest of the system lives in the code. If the full description is too big a bite now, the second route is fine too: the later cycles describe their own area anyway. Details: [docs-generated/ — living documentation](living-docs.md).

The first take of the documentation starts the test conventions too: the doc-sync puts together a **proposal** from the existing material (tests, CI files), and asks about that — not from a blank page.

## What not to do first

- **Do not start with a big refactor.** Rewriting a module as the first cycle is too many unknowns at once: the spec cannot describe what stays unchanged.
- **Do not expect the first cycle to put the whole old test suite in order.** The cycle proves its own behavior; the old tests run in the regression round, their gaps are shown by the first take of the documentation.
- **Do not write the `docs-generated/` folder by hand.** It is the exclusive area of `08`; what you would write by hand belongs in the project's own `docs/` folder.
- **Do not switch on the centralized, PR-based CI route right away**, if the team is still getting acquainted with the framework — for the first cycles the local validation and the cycle end without a PR (or the PR route locally) is enough too; the centralized route can be switched on later, with a `/as-project-setup review-and-merge` run.
- **Do not leave the deploy on `needed` or `planned` until the cycle end**, if the cycle affects deployment — the spec writing warns about it with a question.

## See also

- [Quick start](quick-start.md) — walking one cycle through on a small example;
- [Full cycle vs quick flow](routes.md) — which route fits the task;
- [Concepts](concepts.md) — why the framework works this way, and what it does not claim.
