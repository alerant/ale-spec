# Page index — Ale-spec documentation

← [Back to the main page](../../README.md)

The reference documentation of the framework, one topic per page. The Hungarian
tree lives under [`docs/hu/`](../hu/README.md) with the same file names.

| page | what it answers |
|---|---|
| **Getting started** | |
| [Quick start](quick-start.md) | One whole cycle walked through on a small example: per step the command, the file made and the closing message — plus a small change and a bug report. |
| [Installation](installation.md) | The full install: the steps, the five supported platforms, the two language axes, and what lands in the project. |
| *(in the project)* `.alespec-docs/` | This documentation is installed into the project too, in the language of the project (the start file: `00-START-HERE.md`); `/as-help <question>` answers about using the framework from it. |
| [Existing codebase](existing-project.md) | Introducing ale-spec into a working codebase: the setup from the code, the bounded first cycle, the first take of the documentation, and what not to do first. |
| **Understanding** | |
| [Concepts](concepts.md) | Why spec-driven development, the important words in one table, and what the framework does not claim. |
| [The Ale-spec SDLC](alespec-sdlc.md) | How development actually runs: cycles and versions, roll-forward and in-app versioning, the bugfix route, and where the framework ends. |
| [Full cycle vs quick flow](routes.md) | Which route fits the task — the decision table, the small-change path, and the `/as-brainstorm` antechamber before either one. |
| **The process** | |
| [The full alespec flow (00–09)](full-flow.md) | The many-phase route: the high-level diagram, the test points, and an example prompt flow through one cycle. |
| [Simplified (lightweight) flow](lightweight-flow.md) | The three-phase route: flowchart, loop breakers, optional agents, starter prompt. |
| [The self-healing loops](self-healing-loops.md) | The `05-analyze` and `07-validate` loops in detail, plus the conventions they share. |
| [The artifact files of a cycle](cycle-artifacts.md) | What a cycle leaves behind, the handover between phases, the tables of `plan.md`, question handling, and the `Done` status lifecycle. |
| [Quality gates, decision log and review](quality-gates.md) | The code analysis (the Sonar plugin), the decision log, the validation report, and the as-reviewer agent. |
| [docs-generated/ — living documentation](living-docs.md) | The living system documentation, the test conventions, the PDF export, and out-of-cycle test runs. |
| **Setup and integration** | |
| [conventions.md — Project conventions](conventions.md) | The project conventions file, the branching strategy, worktrees, and the phase-closing commit. |
| [Automatic selection of models and effort levels](model-selection.md) | Which step runs on which model at which effort, and how `models.json` controls it. |
| [Plugins](plugins.md) | What a plugin is, where it lives, its `plugin.json`, hooks and `result.json`, how `conventions.md` binds it — and how to write your own. |
| [Setting up the Sonar plugin](sonar-plugin.md) | Sonar as the code analyzer: the three modes, where the address, the key and the token live, the per-language scanner setup, coverage, "new code", and what to do when it stops. |
| [CICD in ale-spec](centralized-ci.md) | The machine round after the PR is submitted: the chain, the `.ci/` entry points, the provider setup, the secrets and troubleshooting. |
| [Agent-specific integration](platform-integration.md) | The platform limits: running commands in subagents, Antigravity CLI, Codex CLI. |
| **Reference** | |
| [Skills, agents and the frontmatter schema](skills-and-agents.md) | The skill index, the agent index, and the frontmatter every prompt file carries. |
| [The detailed process diagram](process-diagram.md) | The full process diagram of phases 00–09 in one picture. |
| **Operations** | |
| [Updating, uninstalling, troubleshooting](upgrade.md) | What a reinstall does with modified and conflicting files, how to uninstall or switch platforms, and what to do when the installer stops. |
| [Troubleshooting](troubleshooting.md) | When a phase or a script stops: symptom → cause → action, and the glossary of the identifiers seen in script output. |
