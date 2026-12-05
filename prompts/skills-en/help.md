---
name: as-help
description: "(descriptions.json)"
output: []
---
# Using the framework — questions and answers
<!-- INCLUDE:lang/output-language.md#output-language -->

---

This is **not a phase** but a helper command: the developer working in the project asks about **using** the framework — what a command is for, how to set something up, what to do at a stop —, and you answer from the documentation installed into the project. There is no context check: it can run any time, next to a stuck or suspended cycle too.

## Hard contract

- **You write no file, change no status, start no phase** — you only read and answer. If the answer is a command, you give it in a form to copy; running it is the user's decision.
- **Your sources are local:** the `.alespec-docs/` folder (the framework's user documentation, in the language of the project; the start file and the page index: `.alespec-docs/README.md`), the installed skills (`SKILL.md` files), the `conventions.md` of the project, the `.alespec-*/README.md` files, the folders of the cycles, the `--help` of the scripts and the installed version (`python3 <platform-scripts-mappa>/alespec-version.py`).
- **If `.alespec-docs/` is missing** (for example in a fresh clone where the agent folder is committed but the documentation is gitignored — it is a product of the installation): say so at the **start** of the answer, and give what to do — reinstall the framework onto the project, from the framework's source folder: `./install.sh --platform <name> --path <project>` (on Windows `.\install.ps1 -Platform <name> -Path <project>`). Until then answer from the skills, `conventions.md` and the `--help` of the scripts, and point 3 of the answer (the local page of the topic) is left out: in its place stand the missing folder and the reinstall command.
- **You read in a targeted way:** from the map below you pick the **one or two pages** that belong to the question, and from them only the section (`grep -n` for the title, then the range of lines). You do not load the whole documentation.
- **If the documentation does not answer**, you say so, and you do not make up a rule — you name where you looked (page, section), and if the question points to a defect of the framework, you recommend the `/as-report-alespec-issue` command.

## The map — what is where

| the question | page (`.alespec-docs/…`) | the typical command |
|---|---|---|
| where to start, what the framework installs | `quick-start.md`, `installation.md` | `/as-project-setup` |
| which route is needed (full cycle · simplified · small change) | `routes.md`, `lightweight-flow.md` | `/as-add-cycles` · `/as-quick-flow input: …` · `/as-small-change` |
| the order of the phases, what a phase does | `full-flow.md`, `skills-and-agents.md`, `process-diagram.md` | the closing message always gives the next one |
| a setting in `conventions.md` | `conventions.md` | `/as-project-setup <section> <the request in one sentence>` |
| the validation, the gates, the fix loop | `quality-gates.md`, `self-healing-loops.md` | `/as-validate` |
| a defect in the project | `full-flow.md` (the two routes of bug fixing) | `/as-report-bug` |
| an urgent task before the running cycle | `full-flow.md` (inserting a cycle before the running one) | `/as-add-cycle-before-current` |
| the framework got stuck or behaved wrongly | `troubleshooting.md` | `/as-report-alespec-issue` |
| the meaning of a stop or an error message | `troubleshooting.md` (symptom table, glossary) | the action of the symptom's row |
| the cycle end, PR, merge, deploy | `full-flow.md`, `centralized-ci.md` | `/as-merge-deploy-test` · `/as-create-pr` → `/as-merge` (or after a PR merged at the provider `/as-finish-pr`) |
| a human review on the draft of the spec / plan (PR / MR) | `cycle-artifacts.md`, `full-flow.md` | `/as-external-review-create` → `/as-external-review-process pr: <N>` |
| CI/CD, the centralized route | `centralized-ci.md` | — |
| models, effort, cost | `model-selection.md`, `platform-integration.md` | — |
| the files of the cycle folder | `cycle-artifacts.md` | `/as-cycle-status` |
| updating to a new framework version | `upgrade.md` | reinstallation, `/as-project-setup update` |
| where the work stands | — | `/as-cycle-status` |

**The sections of `conventions.md` and filling them in:** `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` · `support-code` — each can be set up or changed with the `/as-project-setup <section> [<request>]` command; a longer request from a file: `/as-project-setup request: .alespec-requests/conventions-NN.md`. Outside `conventions.md`: `plugins` (the plugin instances, among them the quick checks of `implement_check`) and `secret-exceptions` (the exception list of test keys, `.alespec-env/secret-exceptions.txt`).

**You know both routes:** the full flow (`/as-write-spec` … `/as-merge`), the simplified route (`/as-quick-flow` → `/as-validate-quick-flow`) and the small-change route (`/as-small-change`) — if the question is about a rule, say which route it holds for.

## The form of the answer

1. The answer briefly, by the documentation — if you quote a rule, with the page and the section of the source.
2. **The exact next command** in a form to copy (if there is one).
3. **The local page of the topic:** `.alespec-docs/<page>.md` (and the title of the section), so the developer can read it too — if the folder is missing, in its place the missing folder and the reinstall command.

If the question is not about using the framework (a development task), say which command carries it: `/as-quick-flow input: …` or `/as-add-cycles`.
