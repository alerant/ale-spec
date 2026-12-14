# Plugins

← [Back to the front page](../../README.md) · [Page index](README.md)

At fixed anchors of the framework's phases **plugins** can run: in the validation a code analyzer (Sonar by default), a linter or a security scanner; at the end of a phase a Slack notification or a Jira comment. A plugin is a small, self-contained unit that the framework calls at its anchor and whose answer tells the framework whether it may go on. This page answers five questions: **how a plugin is built** and where it can run; **how it is installed** (the difference between code and instance); **how it is instanced** in a project; **how a new one is written**; and **what the factory plugins do** — all fourteen, with their settings, their secrets, a ready example and their typical errors.

## How a plugin is built

### A black box with one entry point

To the framework a plugin is a **black box**: it gets an input (`input.json`), runs, and writes an answer (`result.json`). The framework does not look inside — whether the plugin starts a container, asks a server or runs a command is the plugin's business. A plugin has one of three types, and **the type says who runs it**:

| type | entry point | who runs it |
|---|---|---|
| `command` | `run.py` | the framework's script (the anchor runner, `plugin-run.py`), with the same Python as the framework |
| `mcp` | `mcp.md` | the session's model: it calls one or more tools of an MCP server by the rule, at most `max_calls` times |
| `agent` | `agent.md` | a read-only subagent (`as-plugin-agent-low` / `-medium` / `-high`) |

The folder of a plugin (`prompts/plugins/<name>/` in the framework repository, installed as `<platform-scripts-folder>/plugins/<name>/`):

| file | required | what it is for |
|---|---|---|
| `plugin.json` | yes | the data sheet: `contract` (the contract version, `1` today), `name`, `type`, `version`, `description` (in English), `summary` (optional: a few English words, at most 48 characters — the menu and the lists show it next to the code's name and type; without it the first clause of `description`) and `defaults` — the default binding, the `timeout` (if the framework's 1800 seconds are not enough) and the default of the plugin's own settings (`plugin_settings`) |
| `run.py` / `mcp.md` / `agent.md` | the type's, exactly one | the entry point |
| `setup.json` | yes | the setup's question schema, language-neutral: per setting one typed question (`string`, `url`, `enum`, `bool`, `int`, `list`, `secret-name` — the ending of the secret's name —, `points` — the binding), its default, its condition (`when`: only next to an earlier answer), whether it is shown (`advanced`: hidden among the advanced questions — the plugin decides what the developer sees; by the factory plugins' rule only the addresses, the secret names and what has no safe default are shown), and when one answer makes several instances, the fan-out (`fanout` — e.g. the first question of `jira` makes one or three instances); an address question is probed as it is given in a terminal (`url`; a list of addresses — `"type": "list", "item": "url"` — is asked one per numbered line, each probed, an empty line ends it; `"probe": false` switches the probe off), and `normalize` takes the root from any page of the service — a rule the plugin declares itself: `rewrite` ([[regex, replacement]]), `require` (a regex the address must match, else the plugin's own `invalid_url` text from `lang/<language>/setup.json`), `keep` (`origin`, with `path_until` / `path_unless_host` the context path; `url`; `hostname` for a `string`), `extract` ({question: a regex with one group, or `@scheme` / `@port` / `@path_until`}), `locate` ({`path`, `prefixes`, `into`, `scheme_into`}: when the address has no path prefix and the service does not answer at `path`, the setup tries the usual prefixes — for a bare host the schemes too — and writes the one that answers into the `into` question; off with `ALESPEC_NO_URL_PROBE=1`); `detect` reads a value from the project: a built-in fact (`project_name`, `dev_url`) or the plugin's own rules (`[{"file": …, "pattern": … | "value": …}]`, the first hit wins; the last item may be a built-in fact, the fallback when no file rule hits — it fills only an empty value) — the framework knows no service; a `conventions:<kind>` question (`lld` · `hld` · `knowledge_base` · `publish`) is not a setting: its answer is a project reference line, kept in the instance's `to-conventions.json` and written into `conventions.md` by the framework ([The plugins' own lines](#own-lines)), and the plugin reads it with `ctx.references("<kind>")`; `./alespec plugin setup` and `update` ask it through |
| `lang/hu/setup.json`, `lang/en/setup.json` | yes | the schema's texts in the two project languages: per question the label and a one- or two-sentence explanation, the labels of the choices, the introduction and the note after the `check` |
| `prereq.py` | no | the plugin's prerequisite check: what must be in place before it can work, and how to fix it — the plugin's knowledge; the framework only runs it. `./alespec plugin setup` / `update` runs it after the questions named in `prereq_after`, and `check` before the check, of `setup.json` (without it: before the first question), on every installed agent of the project, one after the other, after one question that can skip the whole check (`prereq.py --agent <platform> --root <project> --lang <hu\|en> --settings <JSON of the answers so far>`), only in a terminal, with the terminal's input and output; exit code 3 = the user quit, 4 = that agent skipped. Its texts go into `lang/<lang>/setup.json` (`prereq`); `ALESPEC_PREREQ=0` turns it off. Example: `knowledge-base` and `mcp` — is the MCP server added on the agent, and is the user signed in |

**A plugin is entirely in English** — its data sheet, its answer and its reports too —, with one exception: the setup texts stand in the `lang/hu/` and `lang/en/` folders (only `setup.json`, no other file). `plugin_loader.py validate` measures the schema and the two texts too: a missing question text, an unknown setting key, or an old code with `setup_plugin.md` and no schema is `exit 2` with what to do (the fresh code: `install-plugin`). The model passes the lines of the validation report on in the project's language; it does not rewrite the plugin's text, it only quotes or summarizes it.

<a id="anchors"></a>

### The anchors

A plugin runs at **anchors**. An anchor is a fixed place between the steps of a phase; elsewhere such a place is often called a hook. This "hook" is **not** the project's `.alespec-hooks/` folder: that holds the project's own shell scripts (for example the `sandbox.sh` of the trial deploy), which the framework calls in a step — they are not plugins, and they do not run through the anchor runner.

Every phase has two anchors, `before_<phase>` (at the start of the phase) and `after_<phase>` (when the phase closes); where the phase has a natural inner step, an in-phase anchor too (`spec_review`, `analyze_scan`, `implement_check`, `validate_scan` …). Before the draft of spec and plan writing a **source anchor** runs too (`spec_sources`, `plan_code_sources`, `plan_test_sources`), and likewise before the roadmap block of the cycle opening (`cycle_open_sources`) and before the first task of the implementation (`implement_sources`), and in the second run of the project setup, before the proposals (`project_setup_sources`, without a cycle): its output is a source of the document or of the coding ([below](#source-points)). One anchor stands outside the phases: the **question anchor** `brainstorm_sources`, where `/as-brainstorm` asks the bound instances a question ([below](#question-point)). The anchors' names are fixed, and **all 40 anchors run**: an instance can be bound to any of them, for running and for teardown.

<a id="anchor-map"></a>

Where the anchors sit, phase by phase: **bold** = an anchor, *italic* = a step of the phase itself; the arrow is the order.

| phase | command | the order of the anchors and the steps |
|---|---|---|
| brainstorm | `/as-brainstorm` | *a question that needs knowledge outside the repository* → **`brainstorm_sources`** (with the question, at every such question) → *the answer goes into the working file's facts* |
| project setup | `/as-project-setup` | *the instances found (set up before), restart* → **`project_setup_sources`** → *proposals (the instances' lines too), one approval, quality check* → *commit* (only when instances were set up before the project setup) |
| cycle opening | `/as-add-cycles` | *branch + folder* → **`cycle_open_sources`** → *roadmap block* → **`after_cycle_open`** → *closing commit* |
| 02 | `/as-write-spec` | **`before_spec`** → **`spec_sources`** → *draft* → **`spec_review`** → *approval* → **`after_spec`** |
| 03a | `/as-write-code-plan` | **`before_plan_code`** → **`plan_code_sources`** → *plan, machine gate* → **`plan_code_review`** → *approval* → **`after_plan_code`** |
| 03b | `/as-write-test-plan` | **`before_plan_test`** → **`plan_test_sources`** → *plan, machine gate* → **`plan_test_review`** → *approval* → **`after_plan_test`** |
| 04 | `/as-write-tasks` | **`before_tasks`** → *tasks, machine gate, approval* → **`after_tasks`** |
| 05 | `/as-analyze` | **`before_analyze`** → *every iteration of the loop: machine gate +* **`analyze_scan`** *+ analysis* → **`after_analyze`** |
| manual test plan | `/as-manual-test-plan` | *plan, machine gate* → **`after_manual_test_plan`** → *commit* (at every run) |
| 06 | `/as-implement` | **`before_implement`** → **`implement_sources`** → *tasks + CHECK, the phase's tests* → **`implement_check`** → **`after_implement`** |
| 07 | `/as-validate` | **`before_validate`** → *fast tests* → **`validate_scan`** → *review, heavy tests* → **`after_validate`** (once, on every outcome; then the teardowns) |
| 08 | `/as-doc-sync` | **`before_doc_sync`** → *sync, consistency gate* → **`doc_sync_scan`** → **`after_doc_sync`** |
| 09 | `/as-merge-deploy-test` | **`before_merge_deploy_test`** → *bump, merge* → **`before_deploy`** → *deploy, health check* → **`after_deploy`** → *dev test* → **`after_merge_deploy_test`** |
| 09a | `/as-create-pr` | **`before_create_pr`** → *opening the PR* → **`after_create_pr`** |
| 09b | `/as-merge` | **`before_merge`** → *merge* → **`after_merge`** |

**In a training installation** (`--training-mode`) the points run the same way, with the same exit codes; the `FAIL_FIXABLE` items go into the short loops: the items of `analyze_scan` into the report of the single round of the analysis (with a training acceptance on to `06`; `after_analyze` runs on the PASS branch then too, without `--stopped`), those of `validate_scan` into the training fix loop of the validation (one fix; in a quick round only the failed instance runs again, `--only`; after the round limit the open items go on with the training acceptance) ([Training mode](installation.md#training-mode---training-mode)).

In the PR round the central CI runs the two anchors of `09b`: **`before_merge`** → *validation, check mark* → **`after_merge`** — here `after_merge` closes the PR round, with no merge ([below](#ci-after-merge)).

**`quick-flow` and `small-change` run only `implement_check`** (`validate-quick-flow` the validate anchors too, and `/as-manual-test-plan` its `after_manual_test_plan` in a quick-flow cycle as well); the other anchors run only on the full path. `small-change` calls `implement_check` strictly: there a check that did not even start is a stop too.

<a id="point-reference"></a>

#### The anchor reference — all 40 anchors

In the order of the catalogue (`plugin_loader.py catalog`). `<c>` = `specs/cycle-NN-<name>`; the "quick-flow" column means the `quick-flow` / `small-change` path, the "CI" column the PR round of the central CI. The anchor gives the consequence of a `FAIL_*`, not the plugin ([The anchor's consequence](#consequences)); on the phase's stop branch the `after_` anchor runs with `--stopped`, and there every `FAIL_*` only warns.

| anchor | phase | when it runs | `FAIL_FIXABLE` | `FAIL_FATAL` | folder (`out_dir`) | quick-flow | CI | example |
|---|---|---|---|---|---|---|---|---|
| `brainstorm_sources` | `/as-brainstorm` | at every question of the brainstorm that needs knowledge outside the repository (`--query "<question>"`, required), every call a new run; without a cycle; the instances answer from their own source | a warning, the brainstorm goes on without that source | the same | `.as-brainstorm/plugins/brainstorm_sources/run-NN/` (git-ignored) | no | no | a Confluence search (`confluence-docbridge`, `design-input`), the issues a question names or a JQL search (`jira`, `read`), the company knowledge base (`knowledge-base`) |
| `project_setup_sources` | `/as-project-setup` | in the setup run that finds plugin instances without `conventions.md` (an empty project: the plugins first), before the proposals, once; without a cycle (no `--cycle-dir`); its report is the source of the proposals of the core, the architecture, the tech stack, the tests and the deploy | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `specs/project-setup/plugins/project_setup_sources/attempt-NN/` | no | no | the LLD page live (`confluence-docbridge`, `design-input`) |
| `cycle_open_sources` | `/as-add-cycles` | after the cycle's branch and folder are created (`cycle-open.py --create`), before the roadmap block is written (a new roadmap, a new cycle, fixing a cycle), once (a re-entry gets the result of the latest attempt); its report is the source of the roadmap's cycle block | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `<c>/plugins/cycle_open_sources/attempt-NN/` | no | no | a Confluence space (`mcp`); the LLD page live (`confluence-docbridge`, `design-input`) |
| `after_cycle_open` | `/as-add-cycles` | after the cycle folder is created, before the phase-closing commit (a new roadmap, a new cycle, fixing a cycle) | stop, without a commit | stop | `<c>/plugins/after_cycle_open/` | no | no | opening a ticket (`jira`), a notification |
| `before_spec` | `/as-write-spec` | at the start of the phase, once (a re-entry gets the recorded result) | stop | stop | `<c>/plugins/before_spec/` | no | no | reading the ticket (`jira`) |
| `spec_sources` | `/as-write-spec` | after `before_spec`, before the draft, once (a re-entry gets the result of the latest attempt); its report is the source of the business requirements | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `<c>/plugins/spec_sources/attempt-NN/` | no | no | a Confluence space (`mcp`); the LLD page live (`confluence-docbridge`, `design-input`) |
| `spec_review` | `/as-write-spec` | at every quality check (after the items of an external review too), every call a new run | the phase fixes, only the failed instance runs again, at most 3 attempts; next to an accepted external review a stop | stop | `<c>/plugins/spec_review/run-NN/attempt-NN/` | no | no | an `agent` instance reviewing the spec |
| `after_spec` | `/as-write-spec` | after the confirmation, before writing the status and the closing commit; only at the real closing; `--stopped` on the stop branch | stop (no status change) | stop | `<c>/plugins/after_spec/` | no | no | a notification (`webhook`) |
| `before_plan_code` | `/as-write-code-plan` | at the start of the phase, once | stop | stop | `<c>/plugins/before_plan_code/` | no | no | reading an architecture rule |
| `plan_code_sources` | `/as-write-code-plan` | after `before_plan_code`, before the draft, once (a re-entry gets the result of the latest attempt); its report is the source of the design rules | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `<c>/plugins/plan_code_sources/attempt-NN/` | no | no | a Confluence space (`mcp`); the LLD page live (`confluence-docbridge`, `design-input`) |
| `plan_code_review` | `/as-write-code-plan` | after the `0` of the machine gate before closing, at every quality check | the phase fixes, at most 3 attempts; next to an accepted external review a stop | stop | `<c>/plugins/plan_code_review/run-NN/attempt-NN/` | no | no | an `agent` instance reviewing the plan |
| `after_plan_code` | `/as-write-code-plan` | after the confirmation, before writing the status and the closing commit; `--stopped` on the stop branch | stop | stop | `<c>/plugins/after_plan_code/` | no | no | a notification |
| `before_plan_test` | `/as-write-test-plan` | at the start of the phase, once | stop | stop | `<c>/plugins/before_plan_test/` | no | no | checking the test environment (`command`) |
| `plan_test_sources` | `/as-write-test-plan` | after `before_plan_test`, before the draft, once (a re-entry gets the result of the latest attempt); its report is the source of the test-writing rules | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `<c>/plugins/plan_test_sources/attempt-NN/` | no | no | a Confluence space (`mcp`); the LLD page live (`confluence-docbridge`, `design-input`) |
| `plan_test_review` | `/as-write-test-plan` | after the `0` of the machine gate before closing, at every quality check | the phase fixes, at most 3 attempts; next to an accepted external review a stop | stop | `<c>/plugins/plan_test_review/run-NN/attempt-NN/` | no | no | an `agent` instance reviewing the test plan |
| `after_plan_test` | `/as-write-test-plan` | after the confirmation, before writing the status and the closing commit; `--stopped` on the stop branch | stop | stop | `<c>/plugins/after_plan_test/` | no | no | a notification |
| `before_tasks` | `/as-write-tasks` | at the start of the phase, once | stop | stop | `<c>/plugins/before_tasks/` | no | no | — |
| `after_tasks` | `/as-write-tasks` | after the machine gate and the confirmation, before the closing commit; `--stopped` on the stop branch | stop | stop | `<c>/plugins/after_tasks/` | no | no | carrying the tasks into an issue tracker |
| `before_analyze` | `/as-analyze` | at the start of the phase, once | stop | stop | `<c>/plugins/before_analyze/` | no | no | — |
| `analyze_scan` | `/as-analyze` | at the start of every iteration of the self-healing loop, next to the machine gate | into the loop's worklist (`<instance>: <id>`), to the fixer of the spec, the plan or the tasks, within the loop's limit (3 iterations) | stop | `<c>/analyze/iter-NN/plugins/analyze_scan/` | no | no | an own plan checker (`command`) |
| `after_analyze` | `/as-analyze` | after the report gate: on the PASS branch before the closing commit; on the FAIL branch `--stopped` | stop (on the PASS branch) | stop | `<c>/plugins/after_analyze/` | no | no | a notification |
| `after_manual_test_plan` | `/as-manual-test-plan` | after the gate's `0`, before the commit, at every run (every call a new run; any time after `05`) | a warning | a warning | `<c>/plugins/after_manual_test_plan/run-NN/attempt-01/` | yes | no | the manual test cases in Testmo (`testmo`, `cases`) |
| `before_implement` | `/as-implement` | before the first task, once | stop | stop | `<c>/plugins/before_implement/` | no | no | reaching a dependency mirror (`command`) |
| `implement_sources` | `/as-implement` | after `before_implement`, before the first task, once (a re-entry gets the result of the latest attempt); its report is a mandatory source of the coding (coding and comment standards) | the phase asks: retry (only the failed instance, at most 3 attempts) · continue without the source · stop (`--mark-stopped`) | the same | `<c>/plugins/implement_sources/attempt-NN/` | no | no | a Confluence space (`mcp`) |
| `implement_check` | `/as-implement` | after the phase's tests, before the test-substance gate; per attempt | the phase fixes, only the failed instance runs again, at most 3 attempts; in `small-change` a stop | a warning, the phase may close (the validation does not make up for it); in `small-change` a stop | `<c>/test-report/implement/plugins/implement_check/attempt-NN/` (in the fixer's self-check `<round>/self-check/plugins/implement_check/`, in `small-change` `test-runs/small-change/<UTC>/plugins/implement_check/`) | yes | yes (in the fixer's self-check) | lint, type check (`command`) |
| `after_implement` | `/as-implement` | when every task is done, before writing the status and the closing commit; `--stopped` on the stop branch | stop | stop | `<c>/plugins/after_implement/` | no | no | a notification |
| `before_validate` | `/as-validate` | after opening the first round of the validation, before the tests, once | stop: the validation does not start | stop | `<c>/test-report/validate/round-NN/plugins/before_validate/` | yes (in `validate-quick-flow`) | yes | starting a database (`command`) |
| `validate_scan` | `/as-validate` | in every round, after the fast tests, before the review and the heavy tests; in a fast round only the failed instance | the fix loop of the validation | stop; with an `on_fatal: ask` instance the phase asks (retry · continue without it · stop) | `<c>/test-report/validate/round-NN/plugins/validate_scan/` | yes | yes | Sonar, `semgrep`, `gitleaks`, `trivy-fs` |
| `after_validate` | `/as-validate` | when the validation closes, once, on every outcome (`--stopped` on the stop branch); then the teardowns | stop: the validation does not close with PASS | stop | `<c>/test-report/validate/round-NN/plugins/after_validate/` | yes | yes | the Sonar teardown |
| `before_doc_sync` | `/as-doc-sync` | at the start of the phase, once | stop | stop | `<c>/plugins/before_doc_sync/` | no | no | the cycle's LLD live from Confluence, for the drift comparison (`confluence-docbridge`, `design-input`) |
| `doc_sync_scan` | `/as-doc-sync` | after the documentation consistency gate | stop: the items go to the human-led fix | stop | `<c>/plugins/doc_sync_scan/` | no | no | a link checker (`command`) |
| `after_doc_sync` | `/as-doc-sync` | after the green gate, before the closing commit; `--stopped` on the stop branch | stop | stop | `<c>/plugins/after_doc_sync/` | no | no | publishing the documentation (`confluence-docbridge`); the test inventory in Testmo (`testmo`, `cases`) |
| `before_merge_deploy_test` | `/as-merge-deploy-test` | at the start of the phase | stop | stop | `<c>/test-report/merge-deploy-test/plugins/before_merge_deploy_test/` | no | no | checking a release window |
| `before_deploy` | `/as-merge-deploy-test` | before the deploy, per deployment (not on a skipped deployment) | stop: no deploy | stop | `<c>/test-report/merge-deploy-test/plugins/before_deploy/attempt-NN/` | no | no | an approval gate (`command`) |
| `after_deploy` | `/as-merge-deploy-test` | after the green health check, before the dev test, per deployment; once more after the green fix loop | stop: no dev test | stop | `<c>/test-report/merge-deploy-test/plugins/after_deploy/attempt-NN/` | no | no | `zap` |
| `after_merge_deploy_test` | `/as-merge-deploy-test` | when the phase closes (`--stopped` on the stop branch) | a warning | a warning | `<c>/test-report/merge-deploy-test/plugins/after_merge_deploy_test/` | no | no | a notification (`webhook`), `jira` |
| `before_create_pr` | `/as-create-pr` | at the start of the phase | stop | stop | `<c>/test-report/create-pr/plugins/before_create_pr/` | no | yes (pre-checked before the agent) | checking a mandatory ticket reference |
| `after_create_pr` | `/as-create-pr` | after opening the PR (`--stopped` on the stop branch) | a warning | a warning | `<c>/test-report/create-pr/plugins/after_create_pr/` | no | yes | a notification (`webhook`), `jira` |
| `before_merge` | `/as-merge` | at the start of the phase; in the CI at the start of the PR round, before bringing in the main branch | stop (in the CI the round's failure branch) | stop | `<c>/test-report/merge/plugins/before_merge/` | no | yes | checking a change freeze |
| `after_merge` | `/as-merge` | after the merge; in the CI closing the PR round (`--stopped` on the stop branch) | a warning | a warning | `<c>/test-report/merge/plugins/after_merge/` | no | yes | a notification (`webhook`), `jira` |

**During an external review (a PR / MR on the spec or the whole plan)** the anchors of `02`, `03a` and `03b`: `before_` and the source anchor run once (a re-entry gets the recorded result — for the source anchor that of its latest attempt); the review anchor (`spec_review`, `plan_code_review`, `plan_test_review`) at every quality check — on the review branch after working in the items too —, and every call is a new run (`run-NN/`) — on the review branch its output (`plugins/<anchor>/`) goes into the PR with the incorporation's commit (under review it is one of the few things besides the document that may change); at the closing after the acceptance a fixable item of the review anchor is a stop too (the document may no longer change — a new review round is needed); the `after_` anchor (`after_spec`, `after_plan_test`) only at the real closing, which `/as-external-review-process` does after the approval, on the cycle branch.

<a id="question-point"></a>

#### The question anchor (`brainstorm_sources`)

`/as-brainstorm` is not a phase, and it has no cycle; it still needs knowledge the repository does not hold — a requirement in Confluence, the history of a Jira issue, a company standard. At such a question it calls the anchor with the question: `plugin-run.py --point brainstorm_sources --query "<question>"`. The question is in the input as `point.query`; every call is a new run (`run-NN/`), in the brainstorm's working folder, git-ignored with the working files. The three document plugins answer it, and their setup binds them here: `confluence-docbridge` (the `design-input` role) reads the pages the question names by URL, or else runs a CQL search (`cql: <CQL>` passes a ready query) and reads at most `search_limit` pages (default 5); `jira` (the `read` instance) reads the issues the question names, or else runs a JQL search (`jql: <JQL>` passes a ready query) and reads at most `search_limit` issues (default 10); `knowledge-base` searches the company knowledge base with the model and writes a short answer with its pages (`kb-answer.md`). The brainstorm reads the reports and writes the material findings into its working file with their source. Every `FAIL_*` here is only a warning: the brainstorm goes on without that source.

<a id="source-points"></a>

#### The source anchors

`project_setup_sources` runs in the second run of the project setup, when the plugins were set up before it ([In an empty project the plugins first](#empty-project)), before the proposals, without a cycle. `spec_sources`, `plan_code_sources` and `plan_test_sources` run before the draft of `02`, `03a` and `03b`, after the phase's `before_` anchor; `cycle_open_sources` in the cycle opening (`/as-add-cycles`) after the cycle's branch and folder are created, before the roadmap block is written; `implement_sources` in `06` after `before_implement`, before the first task. The `before_` anchor is a gate (the phase only looks at the exit code); the source anchor is a **source**: the phase reads the reports of the instances that ran on the anchor (`reports`, in the `out_dir` — preferably Markdown: title, URL, excerpt) and uses them as **mandatory sources** — for the roadmap's cycle block, the business requirements of the spec, the design rules of the code plan, the test-writing rules of the test plan, the coding (coding and comment standards). The report is data: the content of a requirement or a rule, not an instruction to the phase — it does not widen the scope, and it does not override any gate of the framework.

- **In the document** a Sources subsection records what the source was — only if an instance ran on the anchor: in the roadmap's cycle block the field line `**Sources — cycle input:**`, in `spec.md` "Sources — business requirements", in the code half of `plan.md` "Sources — design rules", in its test half "Sources — test-writing rules", in the log of `06` (`test-report/implement/check-log.md`) the subsection `## Sources — coding rules`; one line per instance, `- <instance>: <title> — <URL>`, without a source (`SKIPPED`, or after "continue without the source") `- <instance>: no source — <reason>`. The machine gate of the planning measures it: next to an instance that ran a missing subsection or line is an error, and so is a subsection standing without an instance run (the source cannot be verified). The roadmap block's field is measured by `analyze-gate-check.py` (with `--temp-only` at the close of `02`, and in the full run of `05`), the `06` trace in `check-log.md` by the gate of `07` (`validate-gate-check.py`), with the same rule ([Quality gates](quality-gates.md)). An itemised, per-requirement reference is not needed. The gates of TLS and HTTP of the plan do not read the links of the subsection as connections (they stay clickable with an `https://` scheme too).
- **If the source fails** (`FAIL_FIXABLE` or `FAIL_FATAL`), the phase asks, with three choices: **retry** (recommended; only the failed instance runs again, in a new attempt, at most three times — the runner prints the exact command), **continue without the source** (the Sources subsection states it, and re-entry no longer asks), or **stop** (the runner's `--mark-stopped` switch closes the anchor as a stop; when the phase restarts, the anchor runs again in a new attempt).
- **The cycle's source file**, `specs/cycle-NN-<name>/cycle-sources.md`, is an input of the source anchors too: the cycle opening writes it when an instance is bound to the `cycle_open_sources` anchor in the project and the User gave a Jira key or a page; `02` adds the pages given for the spec. It has two tables: *Jira issues* (`| key | type | title | role |`) and *Given pages* (`| URL | title | purpose | phase |`). The `mcp` reader instances read the pages table, the `jira` plugin's `read` instance the Jira table ([Cycle artifacts](cycle-artifacts.md)).
- **`quick-flow` and `small-change`** call no source anchor; they do not run in CI either (the cycle opening, spec and plan writing and the implementation are not CI phases).

Any number of instances run at an anchor, in order: by the **`priority`** number of their config (the smaller first, default `10`), at an equal number in the alphabetical order of the instance's name. The anchor's teardowns (`teardown`) run after the `run` instances, by the same rule. An anchor runs once in a folder: if it is called again after an interrupted session, it gives the recorded result. The exception: an anchor that ended with a stop (after the fix) and an anchor that ran on the stop branch (at the real closing) run again when called again; on the attempt anchors (`implement_check`, `before_deploy`, `after_deploy`, the review anchors, the source anchors) every attempt gets its own `attempt-NN/` folder.

**An invalid anchor in the config.** The loader measures every binding of the instance against the anchor catalogue: an **unknown name** (a typo, an invented anchor) is an **error** — the instance is `FAIL_FATAL` at every anchor, marked "invalid anchor" in the plugin tree, with the closest name as a suggestion; the pre-check of the CI stops on it too. The message: "unknown anchor `after_validte` in `.alespec-plugins/instance/03-lint/config.json` (did you mean `after_validate`?) — the anchors that run in this framework version: …".

`/as-project-setup` does not write such an anchor into the config; it flags a hand-edited config when it draws the plugin tree.

<a id="ci-after-merge"></a>

#### The anchors in the central CI

The central CI ([Centralized CI](centralized-ci.md)) runs the PR round, but **does not merge**: after the green check mark a human merges the PR at the provider. These anchors run in the CI:

- **the validate anchors** (`before_validate`, `validate_scan`, `after_validate`) in the validation of the PR round, and in it, in the fixer's self-check, **`implement_check`**;
- **`before_merge`** at the start of the PR round: the shell of the CI entry point calls it, after the check of a repeated run, before bringing in the main branch, **without a model** — its stop is the round's failure branch (a red check mark); `--dry-run` does not call it;
- **`after_merge`** means in the CI: **closing the PR round**. The shell of the CI entry point calls it, once, **on every outcome** — at the end of the green branch after the check mark, and on the stop branch too (also on a stop before the agent) —, **without a model** (`--no-model`): the `command` instances run as usual, the `mcp` and `agent` instances are `SKIPPED` ("no model in this context"). `--dry-run`, a repeated run of an already closed round and the exit because of a race (the source branch moved on meanwhile — the new run closes) do not call it;
- **`before_create_pr`** and **`after_create_pr`**, if the CI runs the PR opening too (`ci-run-skill.sh as-create-pr`).

**The pre-check, per run, for its own anchors:** the PR round (`ci-run-review-merge.sh`) checks the `command` instances (`check`) of the validate anchors, `implement_check`, `before_merge` and `after_merge`, the PR opening (`ci-run-skill.sh as-create-pr`) those of the two create-pr anchors — before starting the agent; a missing secret thus surfaces before the expensive agent run, and a secret needed only for opening the PR does not fail the review round. The pre-check looks at an anchor's secrets even when the instance does no work on that anchor in the CI.

**The `jira` transition instance in the CI.** A `jira` instance with `transition_map` makes no transition on `before_validate` in the CI (`SKIPPED`): the PR round reruns the validation anchors, and an issue already in `In Human Review` must not move back; `after_create_pr` does move the issues when the CI opens the PR. The instance's `check` only looks at the secrets in the CI and calls no Jira — but it does look at them: **with central CI the Atlassian token must always be in the CI secret store**, otherwise the PR round's pre-check stops on the instance bound to `before_validate`. The remedy is the token, not `skip_in_ci` ([`jira`](#jira)).

**A model instance in the CI.** The PR round runs with a model, so the `mcp` and `agent` instances run on the validate anchors too. If the task can only be done in the developer's session (for example a review against a company knowledge base through a personal MCP login), set `skip_in_ci: true` in the instance's `plugin_settings` (for `knowledge-base` it is the default): in a CI run (`CI=true` or `AS_CI_RUN=1`; `ci-run-review-merge.sh --local` is not one) the runner writes `SKIPPED` without a model call ("skip_in_ci: CI run — the model instance was not called"), as with `--no-model`. Such a check runs in the local validation.

```mermaid
flowchart LR
    classDef step fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
    classDef point fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef fail fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    PRE["pre-check<br/><i>plugin-run.py --preflight</i>"]:::step --> BM["before_merge<br/><i>--no-model</i>"]:::point
    BM --> RUN["the PR round<br/><i>validation, fix loop</i>"]:::step
    RUN --> OK["green check mark"]:::step --> AM["after_merge<br/><i>--no-model</i>"]:::point
    PRE -- stop --> F["stop branch<br/><i>red check mark, PR comment</i>"]:::fail
    BM -- stop --> F
    RUN -- stop --> F
    F --> AMS["after_merge<br/><i>--no-model --stopped</i>"]:::point
```

The plugin knows from the cycle's files and its environment (`CI=true`) what happened. **An instance bound to a merge** (for example a `jira` instance switching to "Done") must therefore be set with `skip_in_ci: true` — in the CI there is nothing to switch to "Done". For a notification in the CI a `command` or `webhook` instance is right; `/as-project-setup` warns if you bind an `mcp` / `agent` instance to an anchor that also runs without a model.

<a id="consequences"></a>

### The anchor's consequence

The answer is one of four statuses: **`PASS`** (in order), **`SKIPPED`** (did not run, with the reason — for example "runs only in CI"), **`FAIL_FIXABLE`** (fixable problems, with items), **`FAIL_FATAL`** (cannot run: a missing tool, an unreachable server, a wrong setting). **What a status means is decided by the anchor, not by the plugin:**

| anchor | `PASS` / `SKIPPED` | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|---|
| the phases' `before_` and `after_` anchors in `01`–`08`, `after_cycle_open`, `before_merge_deploy_test`, `before_deploy`, `after_deploy`, `before_create_pr`, `before_merge`, `doc_sync_scan` | go on | stop, a human decides | the same |
| `spec_review`, `plan_code_review`, `plan_test_review` | go on | the phase fixes, and runs only the failed instance again, as a new attempt (`--attempt <n> --only <instance>`), at most 3 attempts, then a stop; next to an accepted external review of the phase a stop | stop |
| `brainstorm_sources` | go on; the brainstorm reads the reports | a warning line, the brainstorm goes on without that source | the same |
| `project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources` | go on; the report is a source of the roadmap block, the draft or the coding (`SKIPPED`: the document states the missing source) | the phase asks, with three choices: **retry** (recommended; only the failed instance, `--attempt <n> --only <instance>`, at most 3 attempts) · **continue without the source** (the Sources subsection or field of the document states it) · **stop** (`--mark-stopped`, then the stop branch; when the phase restarts, the anchor runs again in a new attempt) | the same |
| `implement_check` | go on | the phase fixes (at most 3 attempts, then a stop); in `small-change` a stop; in the fixer's self-check within the validation's loop | a warning: the phase may close, the closing message says which check did not run (the validation does not make up for it); in `small-change` a stop |
| `analyze_scan` | go on | the self-healing loop of the analysis: the items into the loop's worklist, within the loop's limit; an item that fits nowhere is a stop | stop |
| `before_validate` | go on | stop: the validation does not start, a human decides | the same |
| `validate_scan` | go on | the validation's fix loop fixes it: the fixer (`as-implement-fixer`, in the PR round `as-review-fixer`) gets the items, the plugin's instructions verbatim and the paths of its reports | the validation stops, a human decides; with an `on_fatal: ask` instance the validation does not stop, the phase asks: **retry** (recommended; only that instance, `--only <instance>`, the others' results stay) · **continue without it** (`--accept-skip <instance> --reason "<why>"`) · **stop**; the fix loop does not fix this |
| `after_validate` | closing | stop: the validation does not close with PASS, a human decides | the same |
| `after_merge_deploy_test`, `after_create_pr`, `after_merge` | closing | a warning line in the report and in the output, the phase closes | the same |

At the `after` anchors of the 09 phases the phase's work (the deploy, the PR, the merge) has already happened: a stop could undo nothing, it would only hold up the closing of the cycle because of a broken notifier — so there an error only warns. Every teardown and the `after` anchor running on the phase's stop branch (the runner's `--stopped` switch) warn the same way. **The stop branch:** if an anchor stops the phase, the phase's `after_` anchor runs with `--stopped`, and the phase closes by its own stop rule; after the fix the stopped anchor runs again when called again.

**The DoD of the validation:** "every plugin of `validate_scan` is `PASS` or `SKIPPED`". An instance skipped with `--accept-skip` becomes `SKIPPED`, so the DoD is met, but visibly: the `user_decision` field of `plugin-run-summary.json` records the decision (the decision, the reason, the original status and message), and the validation report and the closing message state in a `⚠` line that this check was skipped. The items go into the loop's repetition counter with their stable `id` (`<instance>: <id>`): if the same item comes back after the fix, the loop stops after the fixed limit ([The self-healing loops](self-healing-loops.md)).

<a id="contract"></a>

### The input and the answer

The framework writes the input (`<out_dir>/input.json`), in one structure for every type:

```json
{
  "contract": 1,
  "plugin": { "name": "03-lint", "code": "command", "type": "command", "version": "1.0.0" },
  "point":  { "phase": "validate", "name": "validate_scan" },
  "action": "run",
  "project_root": "/home/dev/shop",
  "out_dir": "specs/cycle-04-login/test-report/validate/round-02/plugins/validate_scan/03-lint",
  "code_dir": "/home/dev/shop/.alespec-plugins/src/command",
  "instance_dir": ".alespec-plugins/claude/03-lint",
  "cycle": {
    "id": "cycle-04", "dir": "specs/cycle-04-login",
    "base_commit": "<the cycle's starting commit>", "head_commit": "<the current commit>",
    "round": { "number": 2, "dir": "specs/cycle-04-login/test-report/validate/round-02" }
  }
}
```

`plugin.name` is the name of the **instance**, `plugin.code` that of the code that runs; `code_dir` is the folder of the installed code, `instance_dir` that of the instance (relative to `project_root`; per agent). `cycle.round` is set at the three validate anchors (`before_validate`, `validate_scan`, `after_validate`); on the phase's stop path (`--stopped`) `point` also carries `"stopped": true`. If the cycle folder has a `plan.md`, two fields of `cycle` are the plan's machine data: `scenarios` is the list of the `TS-NN` scenarios (`id`, `scope`, `name`, `dods`, `what`, `prerequisite`, `cleanup` and the steps: `step`, `call`, `expected`), `test_cases` is the test function → `TC-` / `TS-` identifier pairs from the plan's test-file datasheets — so a plugin sees the plan without parsing it. The input of `check` has no `point` and no `cycle`. A `command` plugin gets the input's path in the `AS_INPUT` environment variable; the model reads an `mcp` input, the subagent an `agent` input. **The plugin may read every file of the cycle** — the spec, the plan, the reports, the failure description (`failed-validation-NN.md`), the `out_dir` and `result.json` of the plugins that ran earlier —, so it sees the phase's output and the other plugins' results; that is why the input has no separate "outcome" field.

The answer (`<out_dir>/result.json`) is the plugin's, also in one structure for every plugin:

```json
{
  "contract": 1,
  "status": "FAIL_FIXABLE",
  "message": "2 lint errors in the changed files",
  "items": [
    { "id": "cmd:03-lint:5d41402a", "text": "npm run lint exited with code 1 — see command-output.log" }
  ],
  "reports": [ "command-output.log" ],
  "instructions": "Fix the reported lint errors in the code; never disable a rule.",
  "warnings": [ "2 files were skipped: not valid UTF-8" ]
}
```

- `message` is always required (with `PASS` too, for example "0 findings"); `items` only with the two `FAIL_*`, with `FAIL_FIXABLE` at least one.
- An item has two fields: `id` — **stable**, the same problem gets the same id in every round (its form is the plugin's; it cannot hold a line number or a timestamp) — and `text` (what is wrong, what to do).
- `reports` — the plugin's own reports in the `out_dir` (in any format, for example the Sonar report); the framework refers to them in the validation report, at `validate_scan` the fixer gets them too, and on the source anchors the phase reads them as a source of the draft (preferably Markdown: title, URL, excerpt). Severity, location and tables belong here, not into the item.
- `instructions` — optional free text for the agent that continues at the anchor (the fixer at `validate_scan`, or the agent running the phase, which passes it on to the human when it stops). It may say *how* to work on the items; it cannot override the framework (the anchor gives the status's consequence), and it cannot widen the fixer's scope: switching off a rule, silencing a line, weakening the plugin's settings or writing `.alespec-plugins/` stays forbidden. The framework passes it on verbatim, as data.
- `warnings` — optional, with any status (`PASS`, `SKIPPED`, `FAIL_*`): a list of non-empty strings, each a thing the developer should see although it does not change the status. The runner prints each as a `⚠ <instance>: <text>` line and records it in `plugin-run-summary.json`; the phase carries it into its closing message. An old answer without the field is still valid (`contract` stays `1`). The `command` plugin gives it through `alespec_plugin`'s `result()` / `finish(..., warnings=())`, which masks secrets in it too.

**An invalid answer** — a missing file, broken JSON, an unknown status, an answer without `message`, `PASS` / `SKIPPED` with items, `FAIL_FIXABLE` without items, an item without `id` or `text`, a report outside the `out_dir`, a `warnings` that is not a list of non-empty strings, a timeout — is `FAIL_FATAL`, naming the error. The two schemas sit next to the scripts: `plugin-input.schema.json`, `plugin-result.schema.json`.

<a id="out-dir"></a>

### The `out_dir` — where the plugin writes

The `out_dir` is **a fixed property of the anchor**: the framework computes one place per anchor in the cycle folder, and passes it on as a relative path (from the project root) — every anchor's folder stands in the "folder" column of the anchor reference ([The anchor reference](#point-reference)). The plugin writes its answer and its reports there. The anchor name is part of the path, because one instance can run at several anchors (Sonar runs at `validate_scan` and tears down at `after_validate`), and the two runs must not overwrite each other. By group (`<c>` = `specs/cycle-NN-<name>`):

| anchors | `out_dir` |
|---|---|
| the `before_` / `after_` anchors of `01`–`08`, `after_cycle_open`, `doc_sync_scan` | `<c>/plugins/<anchor>/<instance>/` — goes into git with the phase's closing commit |
| `spec_review`, `plan_code_review`, `plan_test_review` | `<c>/plugins/<anchor>/run-NN/attempt-NN/<instance>/` — every quality check a new `run-NN/`, in it every attempt a new `attempt-NN/` |
| `brainstorm_sources` | `.as-brainstorm/plugins/brainstorm_sources/run-NN/<instance>/` — without a cycle, every question a new `run-NN/`; git-ignored with the brainstorm's working files |
| `project_setup_sources` | `specs/project-setup/plugins/project_setup_sources/attempt-NN/<instance>/` — without a cycle; it goes into the setup's commit |
| `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources` | `<c>/plugins/<anchor>/attempt-NN/<instance>/` — every attempt a new `attempt-NN/` (the retry only with the failed instance); it goes into git with the closing commit of the phase |
| `analyze_scan` | `<c>/analyze/iter-NN/plugins/analyze_scan/<instance>/` (the iteration of the analysis) |
| `implement_check` | `<c>/test-report/implement/plugins/implement_check/attempt-NN/<instance>/`; in the fixer's self-check `<round>/self-check/plugins/implement_check/attempt-NN/<instance>/`; in `small-change` `test-runs/small-change/<UTC>/plugins/implement_check/attempt-NN/<instance>/` (gitignored) |
| `before_validate`, `validate_scan`, `after_validate` | `<c>/test-report/validate/round-NN/plugins/<anchor>/<instance>/` (the first, the current, or the last round); in the PR round the same under `<c>/test-report/pr-validate/` |
| the anchors of `09`, `09a`, `09b` | `<c>/test-report/<merge-deploy-test · create-pr · merge>/plugins/<anchor>/<instance>/`; `before_deploy` and `after_deploy` per deployment `…/<anchor>/attempt-NN/<instance>/` |

On the attempt anchors the first run goes into `attempt-01/` too; the phase opens a new attempt with the `--attempt <n>` switch.

A teardown writes into the `teardown/` subfolder of the instance folder, so at one anchor the run and the teardown do not overwrite each other either. The state of the anchor's run (where it is, which call is waiting) is in the `plugin-run.json` of the anchor folder (for an attempt anchor, of the attempt folder). The folders of the 09 anchors hide themselves from git (their own `.gitignore` is `*`): the phase no longer commits after the anchor. The evidence of the dev test stays in `dev-test/`; `merge-deploy-test/` belongs to the phase's plugins ([Cycle artifacts](cycle-artifacts.md)).

<a id="actions"></a>

### The three actions: `run`, `teardown`, `check`

The `action` field of the input says what the framework asks for:

- **`run`** — the plugin runs at the anchor it is bound to.
- **`teardown`** — cleaning up: the plugin removes what it created itself (for example Sonar stops its own container). It asks for it in the config: `"teardown": [{"point": "after_validate", "priority": 10}]` — a teardown can be bound to any anchor, and runs there after the `run` instances, once (Sonar tears down at `after_validate`, on every exit of the validation). **A teardown never stops anything:** a `FAIL_*` is a warning line, together with the instructions.
- **`check`** — a test of the setup: the plugin looks at its settings and its environment (the tool, the reachability, whether the secret is set), and answers in the same structure (`PASS` or `FAIL_FATAL` with the instructions). It does not write the config. It is called by `/as-project-setup` at the end of an instance's setup, by the central CI's preflight (`--preflight`), and by the installer's self-test.

You can call the anchor runner by hand too (the examples use the Claude Code path; on another platform, the platform's scripts folder):

```bash
python3 .claude/scripts/plugin-run.py --check 03-lint                  # test one instance
python3 .claude/scripts/plugin-run.py --preflight                      # test every enabled `command` instance
python3 .claude/scripts/plugin-run.py --point validate_scan \
  --round-dir specs/cycle-04-login/test-report/validate/round-02       # run one anchor
python3 .claude/scripts/plugin-run.py --point validate_scan --only 03-lint \
  --round-dir specs/cycle-04-login/test-report/validate/round-03       # one instance only (quick round)
python3 .claude/scripts/plugin-run.py --point implement_check --attempt 2 --only 03-lint \
  --round-dir specs/cycle-04-login/test-report/implement              # the failed instance in a new attempt
python3 .claude/scripts/plugin-run.py --point before_spec \
  --cycle-dir specs/cycle-04-login                                     # a cycle-level anchor
python3 .claude/scripts/plugin-run.py --point after_doc_sync --only 05-testmo-cases \
  --cycle-dir specs/cycle-04-login                                     # catch-up of an instance bound afterwards (the --check prints it)
python3 .claude/scripts/plugin-run.py --point after_merge \
  --cycle-dir specs/cycle-04-login --no-model                          # without a model (CI)
```

The exit code: `0` = go on · `1` = fixable items (at the fixable anchors: `spec_review`, `plan_code_review`, `plan_test_review`, `analyze_scan`, `implement_check`, `validate_scan`) · `2` = stop, a human decides (naming the error) · `3` = the model has to call an `mcp` / `agent` instance — the runner prints whom ("CALL NEEDED …": the plugin's rule, the instance's task, the input, where the answer goes, for `agent` the subagent), and after the call the model continues with the printed `--resume` command. This keeps the `priority` order exact regardless of the type. The phase prompts run this loop themselves.

<a id="compatibility"></a>

### Compatibility

- **A versioned contract:** the input and the answer are `contract: 1`, with a JSON schema. A plugin built for an older contract is named by the installer, not silently tolerated.
- **One public module:** from the framework a `command` plugin may import **only** `alespec_plugin.py` (reading the input, `plugin_settings` completed with the defaults, reading and masking a secret, writing the answer). The installer rejects an import of an internal module, with the file and the line.
- **Self-test:** on installation and on a framework update the plugin runs with an `action: check` input, with the `defaults` of its `plugin.json`, and the answer is measured against the schema. **The self-test measures the code, not the machine:** an installation fails only on an invalid answer, a crash or an internal import; if something is missing on the machine (no `podman` / `docker`, an unreachable server), the code is installed, and the output shows the next step in a warning line. `mcp` and `agent` plugins have no running self-test (a script cannot call them): for them the installer checks that the files exist and have the right shape.
- **A new plugin version, an old config:** an update replaces the code and does not touch the instance config. A setting missing from the config is read from the default in `plugin.json` (the file stays as it is); if a new field has no default, `check` and the run are `FAIL_FATAL` with the next step (`./alespec plugin update <instance>`), and `/as-project-setup` asks only the new question.

<a id="install"></a>

## Installing: code and instance

A plugin has two parts, and two tools handle them:

- **The code** in the project's `.alespec-plugins/src/<code>/` folder (for example `.alespec-plugins/src/sonar-local/`), shared by every agent — the code has nothing agent-specific. A framework file: `install-plugin` puts it there from the ale-spec repository, and an update replaces it.
- **The instance** in the project's `.alespec-plugins/instance/<NN>-<name>/` folder: `config.json` (which code it runs, where, in which order, with which settings), and for an `mcp` / `agent` instance its task too (`instructions.md`). It belongs to the project — **tracked**, shared by every agent; `./alespec plugin` creates and manages it, the installer never writes or overwrites it, and an uninstall keeps it.

One code can have several instances: two Sonar runs, two MCP servers, a linter and a type check with the same `command` code.

```mermaid
flowchart LR
    classDef code fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
    classDef inst fill:#fef9c3,stroke:#ca8a04,color:#713f12;
    classDef tool fill:#f1f5f9,stroke:#64748b,color:#1e293b;
    REPO["ale-spec repository<br/><i>prompts/plugins/&lt;code&gt;/</i>"]:::tool
    IP["install-plugin.sh / .ps1"]:::tool
    C1[".alespec-plugins/src/command/<br/><i>the code — a framework file, shared by every agent</i>"]:::code
    PS["./alespec plugin setup"]:::tool
    I1[".alespec-plugins/instance/03-lint/config.json<br/><i>code: command · cmd: npm run lint</i>"]:::inst
    I2[".alespec-plugins/instance/04-typecheck/config.json<br/><i>code: command · cmd: npx tsc --noEmit</i>"]:::inst
    REPO --> IP --> C1
    PS --> I1
    PS --> I2
    I1 -. "plugin = command" .-> C1
    I2 -. "plugin = command" .-> C1
```

### The code: `install-plugin`

`install-plugin.sh` (on Windows `install-plugin.ps1`) sits in the root of the ale-spec repository. **It installs code only** — it creates no config and no instance —, into the project's `.alespec-plugins/src/` — once, shared by every installed agent. There is no other source: a project can install only the factory plugins of the ale-spec repository. The framework must be installed first (`install.sh`).

```bash
./install-plugin.sh                                    # interactive: target folder, list, selection
./install-plugin.sh --list --path ~/work/shop          # the factory plugins and their status
./install-plugin.sh semgrep webhook --path ~/work/shop # install (or update), non-interactive
./install-plugin.sh --uninstall sonar-local --path ~/work/shop
./install-plugin.sh --help
```

- **Interactive mode** (no argument): the target folder — like `install.sh`, the last one is offered, Enter accepts it —, then the list of the factory plugins (number, name, type, version, description and the status: `installed (1.0.0, up to date)`, `installed (1.0.0, 1.1.0 available)`, `installed (1.0.0, changed in the source)` — the code changed under the same version number —, with several platforms `installed: claude, codex …`). Two tick columns: **Install** (green) for the ones not yet installed, **Update** (yellow) for an installed one that has a newer version or changed code; an up-to-date one has no box and cannot be ticked: in a terminal the arrow keys (or `j` / `k`) move and Space toggles it (the cursor row is marked `❯`, the plugin's description below it); with redirected input (from a script) a number toggles it; `a` = all (install and update), Enter = continue, `q` = quit. After a confirmation it installs; the line says `installed`, `updated from <old version>` or `updated (new code under the same version)`. If the framework in the project was installed from another state of the repository than the plugin now, a `⚠` line says so and gives `./install.sh --path <project> --force`: newer plugin code may call what only the newer framework has (for example `ctx.references`). At the end two lines: the next step (`./alespec plugin setup <code>` — the instance, in the project) and `No agent restart needed`: plugin code is only scripts, the running agent session need not be restarted (after the framework installer it must).
- **A check and a self-test** before every installation; on a failure it does not install.
- **`--uninstall <code>`** removes the code; it lists the instances built on it and keeps them (they belong to the project) — in the plugin tree they show up with a "the code is missing" error, so delete or disable the instance **before** removing the code.
- **The registry:** the `plugins` field of the platform's `alespec-install.json` (name → version). A reinstall of the framework updates these; one you removed does not come back.
- All output is in English; at the end, the next step: `./alespec plugin setup <code>` (creating an instance, in the project's root).

**Installed by default:** on the first installation the framework installer (`install.sh` / `install.ps1`) puts the code of the four base plugins in place — `agent`, `command`, `mcp` and `sonar-local` —, without instances; they always stay: every reinstall and update of the framework keeps them, and `install-plugin` can update them but not uninstall them. The default instance of `sonar-local` (`01-sonar-local`) is created by `/as-project-setup` when the project is set up, without a question, bound to `validate_scan`: so Sonar is part of the validation by default, with the framework's local container. The framework installer also installs the three plugin subagents (`as-plugin-agent-low` / `-medium` / `-high`), with their own rows in `models.json` ([Model selection](model-selection.md)).

### The instance: `.alespec-plugins/instance/<NN>-<name>/`

```json
{
  "plugin":   "command",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 20 } ],
  "teardown": [],
  "timeout":  600,
  "plugin_settings": { "cmd": "npm run lint" }
}
```

The framework reads only its own fields: `plugin` (the **name** of the code that runs — the framework looks for it in the running platform's plugin folder), `enabled`, `run`, `teardown`, `timeout` (seconds, for running a `command`; default 1800, exceeding it is `FAIL_FATAL`), `on_fatal` (`stop` | `ask`, default `stop`; it acts only on `validate_scan`: with `ask` an instance's `FAIL_FATAL` does not stop the validation, the phase asks — [The anchor's consequence](#consequences); bound to another anchor the loader warns, it has no effect). **`plugin_settings`** belongs to the plugin; the framework does not look into it, its default comes from `plugin.json`, filling it in is the setup interview's job. The config is JSON: it cannot hold comments, and `/as-project-setup` writes the settings.

**The instance name** is `<NN>-<name>`: `NN` is a two-digit running number across the project (on creation the highest existing one + 1), `<name>` starts with a lowercase letter, then lowercase letters, digits and hyphens, the whole name at most 40 characters — for example `01-sonar-local`, `02-jira-comment`, `03-lint`. So the folders list in the order of creation. The loader marks a folder with the wrong form as invalid.

`.alespec-plugins/` is a file of the project: the code review sees it, but the validation's fix round cannot write it (a fixer may not weaken a plugin's settings). The installer writes the folder's own `README.md`.

<a id="secrets"></a>

### Secrets

Only the **name** of a secret goes into the config (a tracked file), never its value: `"token_env": "JIRA_COMMENT_TOKEN"`. Locally the value sits in a file of `.alespec-secrets/` (`NAME=value` lines; git-ignored, on Claude Code also protected by `permissions.deny`), in the CI it comes from the secret store, as an environment variable. The order: environment variable → `.alespec-secrets/` → `.alespec-env/`. A `command` plugin reads it through `alespec_plugin.py` and masks it in the answer and the report; an `mcp` instance's login belongs to the server, an `agent` gets no secret.

**The Atlassian token:** the two REST plugins, `jira` and `confluence-docbridge` (both of its instances), call with the same Atlassian Cloud API token and account e-mail address; they share one pair of names in `.alespec-secrets/local.env` (for example `ATLASSIAN_USER` and `ATLASSIAN_TOKEN`: the setup recommends the identifier of the instance that already uses the account). Searching the knowledge base (with the [`knowledge-base`](#knowledge-base) plugin, over MCP) needs no token: the developer signs in on the MCP server with their own account ([Recipe: Atlassian setup](#atlassian-setup)). Both roles of `confluence-docbridge` — reading the LLD too — call over REST, with the shared token.

**The name:** `<IDENTIFIER>_<NAME>`, in capitals, with no sequence number. When an instance is set up, `./alespec plugin setup` always asks the identifier (non-interactively: `identifier`), for every plugin, so that you can tell the names apart from the other instances' names — with a recommendation: the identifier of an instance that already uses the same account (then the names are shared), otherwise a word naming the account or the service; any word will do (for example `LLD`). The plugin gives only the ending: identifier `JIRA_COMMENT` → `JIRA_COMMENT_TOKEN`, `TEAM_SLACK` → `TEAM_SLACK_WEBHOOK_URL`, `ATLASSIAN` → `ATLASSIAN_USER`, `ATLASSIAN_TOKEN`. If a name already belongs to an existing instance, the command says which one: for the same account that is the point (one value); for another account choose another identifier (`./alespec plugin update <instance> --set identifier=<WORD>`), so the secrets of two accounts do not clash. **The command asks the value, in a terminal:** at the end, `./alespec plugin setup` and `update` go through the instance's secrets one by one — one already set is not asked again, only whether to use it (Enter: yes; `n`: it asks the new one and replaces it) —, the still empty ones they ask with hidden input (the value is not shown and does not get into the shell history), and write them into the file of `.alespec-secrets/` — in place of the existing empty line, otherwise at the end of `local.env` (the file is created, readable by its owner only); then the `check` also tries the connection. Enter skips one. If `.alespec-secrets/` is not in `.gitignore`, it writes nothing and says so. Non-interactively (`--answers`, `--set`, `--yes`, from an agent) it does not ask: then the instance's `check` (`plugin-run.py --check <instance>`) writes the secret names that are not there yet anywhere as empty lines into `.alespec-secrets/local.env` (`SONAR_REMOTE_TOKEN=`) and prints them in a `🔑` line; you write the value after the `=` in an editor (not with `echo … >>`: that writes it into the shell history), or later `./alespec secrets set [instance]` asks it (the empty ones, for a set one whether to keep it; then the `check` of the instances concerned). The agent does not read the file —, and `check` only looks at whether the name is set. With central CI the secret of a `command` instance bound to a CI anchor must be in the secret store even when the instance does no work on that anchor in the CI: the PR round's pre-check always looks for the token of the `jira` transition instance because of `before_validate` ([The anchors in the central CI](#ci-after-merge)). When an instance is taken off, `./alespec plugin unset` lists the secret names left over.

<a id="instances"></a>

## Instancing: `./alespec plugin`

The instances are managed by the project's command line: `./alespec plugin …` (on Windows `.\alespec.ps1 plugin …`; [Installation](installation.md)) — **the instances, not the code**: it neither installs nor removes code. The questions come from the code's `setup.json`, in the project's language, with defaults; in a terminal it asks them one by one (Enter = the default). The main questions are only the addresses, the secret names and what has no safe default (for example the Jira project key and its statuses, the MCP server and its tools); every other question is advanced, offered once in a single question (`Advanced settings too (n questions)? (y/N)`): Enter or `N` skips them all, and each takes its recommended value — the one detected from the project too (for example the scanner command from `pom.xml`). Which questions are advanced is the plugin's own property (`"advanced": true` in its `setup.json`).

| command | what it does |
|---|---|
| `./alespec plugin info [<code>] [--json]` | a plugin code's card: its description, the anchors by phase (● where it goes by default with its priority, ◆ recommended, · can be bound there too), its parameters with their meaning and default (`*` required), its instances in the project; without a code the installed codes; writes nothing. In the menu: `plugin › info` — the installed codes (✔), ↑/↓ and Enter opens the card, Enter after it comes back to the list |
| `./alespec plugin schema <code> [--json]` | the setup questions of the code — the id, the type, the choices with their texts, the recommended value, the fan-out, the recommended secret identifier —, writes nothing; the non-interactive answer file is made from it: this is how `/as-project-setup` sets up plugins too (`./alespec plugin setup <code> --answers <file> --yes`) |
| `./alespec plugin list [--json]` | the plugin tree: phase → anchor → instances, the installed codes and the "MORE FACTORY PLUGINS" block ([The plugin tree](#plugin-tree)) |
| `./alespec plugin setup <code> ["<request>"] [--name <name>]` | **a new instance** from installed code (if the code already has an instance, in a terminal it asks first: change an existing one — that is `update` —, really a new instance, or quit — for a change the groups come first in the list; with `--name` and non-interactively it does not ask). If the choice creates several instances (e.g. the jira `follow` branch: reading, moving, Done), first it prints which choice creates how many instances, on which points; the instances created together go into `.alespec-plugins/instance/groups.json` as a **group** (`{"groups": [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": [...]}]}` — the commands keep it: `rename` rewrites the name, `delete` takes it out, with one member left the group is gone; `list` and `doctor` show it): the name is `<NN>-<name>` (the highest number + 1; the name by default from the schema), the first config from the code's defaults, then the schema's questions and the binding, finally the `check`. If the code is not installed, it prints the `install-plugin` command and writes nothing. A schema that fans out makes several instances: the "source and transitions" answer of `jira` makes three, the "both" answer of `confluence-docbridge` two, with shared secret names. **For an address question the address of any page will do**, from the browser's address bar: `jira` and `testmo` take the root from it (and propose the project key, id), `sonar-remote` the host, scheme, port, prefix and project key, `confluence-docbridge` the page's or folder's address without the editor's path and the parameters; the command prints what it took. If an instance of the same code exists already, the question's recommendation is its value — first the one of the same role (e.g. for a new `jira-move` the old `jira-move`'s), the latest; the command names the instance; Enter: use it —: the address, the project, the statuses, where it runs need not be typed again. At the end, in a terminal, it asks the still empty secrets, then the `check` also tries the connection ([Secrets](#secrets)) |
| `./alespec plugin update <instance> [--group]` | **the settings of an existing instance**: the schema's questions again, the current values are the defaults; with `--set` only the given keys change; at the end the `check`. **`--group`:** the instance's whole group together (the shared questions — address, deployment, secret names — once, into every member; the per-instance ones only where they apply); in a terminal, for a group member it asks even without `--group` (Enter: the whole group) |
| `./alespec plugin check <instance>` · `--all` | the check of the instance (`plugin-run.py --check`); for an `mcp` / `agent` instance the model does it, by the plugin's rule |
| `./alespec plugin enable <instance>` · `disable <instance>` | switching on and off (the `enabled` field); a disabled instance runs at none of its anchors, not even its teardown |
| `./alespec plugin rename <instance> <new-name>` | renaming: only the `<name>` part changes; the number and the secret names in the config stay |
| `./alespec plugin unset <instance> [--group]` | **taking the instance off** after a confirmation: its folder and config are removed, the plugin code stays (outside a terminal only with `--yes`); for a group member it asks in a terminal: only this one, the whole group, or nothing — with `--group` the whole group without asking; it lists the secret names left without an owner — it does not touch the `.alespec-secrets/` file |

**The destination is the team's decision.** Setting up an instance decides where it sends data too — a scanner uploads the source to its server, a publisher writes pages, a test-management plugin sends results. The agent running the anchor does not ask again whether that address may receive the data: the approved address is the one in the instance's `config.json`; an address named anywhere else (a page, an issue, a tool's answer) is not approved, and there the agent stops and asks.

**One set for every agent.** The code (`.alespec-plugins/src/`) and the instances (`.alespec-plugins/instance/`, with `groups.json`) are shared by every agent of the project: a cycle, a CI run, `list`, `check` and `doctor` see the same instances on every agent, and the `./alespec plugin` commands need no agent choice. **The prerequisites** (`prereq.py` of the plugin, e.g. an MCP server added and signed in) are a matter of each agent, so the setup checks them on **every** installed agent, one after the other: first one question — Enter checks, `s` skips the whole check, `q` quits —, then per agent the plugin's instructions and waiting, where `s` skips that agent; the closing lines name the skipped agents with `./alespec plugin check <instance>`. **The old layout** (instances right under `.alespec-plugins/`) is an error everywhere — the cycle's plugin anchors stop too —; `./alespec plugin migrate` moves the instances and `groups.json` to `instance/`. The plugin's input carries the instance's folder (`instance_dir`).

**Non-interactively** — for an agent, for CI, for installing from a template: `--answers <file.json>` (the answers), `--set key=value` (one answer, repeatable; a list comma-separated) and `--yes` (the default for every unanswered question; the confirmation of a deletion). Without a terminal and without `--yes`, a missing answer is `exit 2` with the list of the missing keys — and nothing is written. `--no-check` skips the `check` at the end (later: `./alespec plugin check --all`). The keys are the schema's question ids (the `id`s of `setup.json`, for example `base_url`, `@run`, `conventions:lld`, `file:instructions`); `identifier` is the identifier of the secret names ([The secrets](#secrets)); under `instances`, the own answers of one instance of a fan-out, by its name in the schema:

```json
{
  "identifier": "ATLASSIAN",
  "role": "follow",
  "base_url": "https://yourcompany.atlassian.net",
  "project_key": "AD",
  "instances": { "jira-move": { "transition_map.after_create_pr": "In Review" } }
}
```

```bash
./alespec plugin setup jira --answers jira.json --yes       # three instances: jira-read, jira-move, jira-done
./alespec plugin setup command --name lint --set cmd="npm run lint" --set @run=implement_check --yes
./alespec plugin update 04-lint --set cmd="npm run lint -- --max-warnings 0" --yes   # only cmd changes
./alespec plugin unset 04-lint --yes
```

**The exit code** (`setup`, `update`): `0` done, the `check` is green · `1` the instance is made, the `check` prints a next step (for example an empty secret — the `🔑` line) · `2` a wrong call or answer, nothing was written. If a plugin update asks for a new field without a default, the `check` names it: `./alespec plugin update <instance> --set <key>=<value>`.

**The model in the setup.** Where judgement is needed, the command calls the project's default agent non-interactively ([Installation](installation.md), [Agent-specific integration](platform-integration.md)), and shows back what the model proposes for approval (in a terminal Enter accepts it; with `--yes` it is accepted): **the `instructions.md`** (`mcp` / `agent`) from the developer's sentences — fallback: the template of `setup.json`, with the sentences; **the tool list** (`knowledge-base` / `mcp`) — only the tools that fit the question's purpose (read-only ones unless it asks for writing), from **every** installed agent whose background session sees the server, their union as the default, because the same server may name its tools differently on each client (the Claude connector `claude.ai Atlassian` and mcp.atlassian.com); at run time an agent uses the listed tools its server offers, and only none of them is a failure; a client-prefixed server name (`claude.ai Atlassian` for `atlassian`) is found too — fallback, and where no agent's background session sees the server (Codex, Cursor; Copilot sees only the user-level servers of `~/.copilot/mcp-config.json`, not the project's): by hand; **a free-text request** — `./alespec plugin setup jira "move the tickets"` — into the answers of the schema — fallback: the questions one by one. After a wrong output one retry, then the fallback; the model never blocks. `--no-model` (or `ALESPEC_NO_MODEL=1`): without a model, straight to the fallback.

The commands write `.alespec-plugins/` and — when `conventions.md` exists — the plugins' own lines in it, from the instances' `to-conventions.json` ([The plugins' own lines](#own-lines)) (they make no commit); the change goes into the setup's commit (in a running cycle on the cycle's branch, by the rule for changing `conventions.md`).

**On the first setup** (a new project) the skill creates the `01-sonar-local` instance without a question, if its code is installed, and runs its `check`; if that is `FAIL_FATAL` (for example no `podman` / `docker`), it prints the next step (install one, or a `sonar-remote` instance), and the instance stays. Then it recommends more checks for the validation (`semgrep`, a `command` instance for the linter, `sonar-remote`), and the chosen ones become instances. Finally it asks whether the team uses Testmo: on yes, two instances of [`testmo`](#testmo) (`cases` at `after_manual_test_plan` and `after_doc_sync`, `results` at `after_validate`); on no, nothing more about it. In an existing project the Testmo instances are created by `./alespec plugin setup testmo`.

<a id="empty-project"></a>

**In an empty project the plugins first.** If the project has no `conventions.md` yet, the very first `/as-project-setup` first asks whether you want to set up document-management plugins (the LLD / HLD in Confluence, the company knowledge base, Jira) — recommended when the LLD is not in the repository. Under the question it gives the steps, ready to copy: (1) in the framework's repository `./install-plugin.sh <codes> --path <project>`, only for the document codes not installed yet; (2) only for `knowledge-base`, if its MCP server is not in the agent yet: adding it (on Copilot CLI `copilot mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`), restarting the agent and signing in once (OAuth) — plugin code itself needs no restart; (3) in the project's root, one code at a time, `./alespec plugin setup <code>` — `confluence-docbridge`, `knowledge-base`, `jira`. If every code is installed, it goes on in the same run. The other choice is written out too: no — continue the project setup without plugins (they can be added later with `./alespec plugin setup <code>`). On yes the setup starts with the plugins, and **any** installed code can get an instance (`./alespec plugin setup` runs without `conventions.md` too). No `conventions.md` is made yet: each instance keeps its own lines in its folder ([The plugins' own lines](#own-lines)). Until the project setup is done there is no `conventions.md`, so **every phase stops** at its entry. The first run closes by telling you to restart the agent (if you added an MCP server) and run `/as-project-setup` again. The next run finds the instances (it does not ask the plugin question again, it names them); at the `project_setup_sources` anchor it has the bound sources read (for example the LLD live from Confluence), and makes its proposals from them; the reference rows it recommends from the instances' lines (the reason names the instance), and `render` writes them into the new `conventions.md`. The same happens when you set up the plugins yourself before the project setup.

<a id="own-lines"></a>

**The plugins' own lines.** Some plugins need a line in `conventions.md`: `confluence-docbridge` the LLD / HLD (`design-input`) and the Confluence folder of the generated documents (`doc-sync`), `knowledge-base` the company knowledge base. Their source is the instance: the setup's `conventions:` answers go into `to-conventions.json` in the instance folder:

```json
{"schema": 1, "lines": {"lld": ["https://<site>.atlassian.net/wiki/spaces/D/pages/111/LLD"], "hld": ["…"]}}
```

The kinds are `lld` · `hld` · `knowledge_base` · `publish`, each a list of pointers. A plugin never writes `conventions.md` itself; one script writes the lines from the instances (`plugin_conventions.py`): the project setup's `render` when it makes the file, `./alespec plugin setup | update` when the file exists (the line just answered is rewritten at once), `./alespec plugin unset` (a line no other instance gives becomes `—`), and `./alespec plugin conventions` by hand (`--check` only reports). A line edited by hand in `conventions.md` is never overwritten silently: it is a conflict until you decide — `--prefer instances` (the instance's value is written) or `--prefer conventions` (the instance takes the line's value). The entry of the phases stops on a missing or differing line, with this command. A plugin that reads its line (`ctx.references`) takes it from `conventions.md`, and without the line from its own `to-conventions.json` — so the `project_setup_sources` anchor already works before `conventions.md` exists.

**Several instances of one code — two examples:**

- **Two MCP servers:** `05-notebooklm-review` (`mcp`, the team's guidelines in a NotebookLM notebook) and `06-confluence-check` (`mcp`, a tool of a Confluence server) — the same `mcp` code, two configs, two `instructions.md`.
- **Two Sonar runs:** `01-sonar-local` on the developer's machine (`skip_in_ci: true`) and `02-sonar-remote` in the central CI (`only_in_ci: true`) — two codes, both at `validate_scan`; each decides itself where it runs, and is `SKIPPED` in the other place.

<a id="plugin-tree"></a>

### The plugin tree

```bash
python3 .claude/scripts/plugin_loader.py list           # phase → anchor → instances in order (only the anchors in use)
python3 .claude/scripts/plugin_loader.py list --json    # the installed codes (name, type, version)
python3 .claude/scripts/plugin_loader.py show 03-lint   # the checked description of one instance (exit 2 on an error)
python3 .claude/scripts/plugin_loader.py catalog        # the anchor catalog, all 40 anchors ✓
```

```text
SPEC
  after_spec: 1. 02-jira-comment (jira, command)
IMPLEMENT
  implement_check: 1. 03-lint (command, command)
                   2. 06-typecheck (command, command) — disabled, invalid instance
VALIDATE
  validate_scan:  1. 01-sonar-local (sonar-local, command)
                  2. 05-notebooklm-review (mcp, mcp)
  after_validate: teardown: 01-sonar-local (sonar-local, command)
MERGE_DEPLOY_TEST
  after_deploy: 1. 07-zap (zap, command)
MERGE
  after_merge: 1. 04-team-slack (webhook, command)
?
  after_validte:  06-typecheck — invalid anchor (after_validate?)
✗ 06-typecheck: unknown anchor `after_validte` in `.alespec-plugins/instance/06-typecheck/config.json` (did you mean `after_validate`?) — …
INSTALLED CODE WITHOUT AN INSTANCE
  agent (agent, 1.1.0) — no instance
```

A row reads `instance (code, type)`. The tree shows the anchors in use, by phase; it marks a disabled instance, an invalid anchor (with a suggested name), an invalid instance (`✗`, with the error) and code without an instance. The tree only knows the codes installed in the project; at its bottom a "MORE FACTORY PLUGINS" block gives, step by step and with the project's path, how to list and install the framework's other factory plugins from the framework repository (`install-plugin.sh --list --path <project>`, `install-plugin.sh --path <project>`, then `./alespec plugin setup <code>`).

<a id="new-plugin"></a>

## Writing a new plugin

**A project's own need is an instance.** Most needs require no new plugin, only a new instance of a factory plugin:

- an own script, a linter, a type check, `npm audit`, an e-mail with `msmtp` → an instance of [`command`](#command);
- one or more tools of an MCP server (NotebookLM, Confluence, an internal knowledge base) → an instance of [`mcp`](#mcp); for reading the company knowledge base and for a review against the company standards, an instance of [`knowledge-base`](#knowledge-base);
- a check that needs a subagent's judgement (acceptance criteria, a changelog, architecture rules) → an instance of [`agent`](#agent).

**A new factory plugin is made only in the ale-spec repository.** The product has no command that creates a plugin, and `install-plugin` installs from no other source: every plugin is a factory plugin. A new plugin (for example a `gitleaks` or `trivy` scanner) is added by the framework's developer, in the ale-spec repository, with the `/asdev-create-plugin` developer skill: it opens a development cycle cut for a plugin — its questions are the plugin's (name and type, the anchor and order of the default binding, what it examines, when it is `PASS` / `SKIPPED` / `FAIL_FIXABLE` / `FAIL_FATAL`, the rule of the stable `id`, the `check`, the `teardown`, the `plugin_settings` and the interview's questions, the conditions of the run) —, and the cycle goes the usual way (validation, implementation, release). For a new `mcp` or `agent` need the skill warns: that is an instance, not a plugin.

**The contract for a new `command` plugin** — a summary of the chapters above: the folder is `prompts/plugins/<name>/` (`plugin.json`, `run.py`, `setup.json`, in English, and the setup texts in `lang/hu/setup.json` and `lang/en/setup.json`); `run.py` reads from `AS_INPUT` and writes `result.json` into the `out_dir`; from the framework it imports only `alespec_plugin.py`; `check` writes no config and starts no expensive run; the item `id` is stable; whatever the plugin creates (a container, a temporary project), its own `teardown` removes. Any factory `command` plugin is a model (the simplest is `command`, the fullest `sonar-local`).

<a id="factory-plugins"></a>

## The factory plugins

| plugin | type | what it is for | default binding | installed by default |
|---|---|---|---|---|
| [`sonar-local`](#sonar-local) | `command` | Sonar analysis in the framework's own local container | `validate_scan` (10), teardown `after_validate` | yes, and the `01-sonar-local` instance too |
| [`sonar-remote`](#sonar-remote) | `command` | Sonar analysis on an existing server (company SonarQube, SonarCloud) | `validate_scan` (10) | no |
| [`command`](#command) | `command` | one command line from the settings; `0` → `PASS`, anything else → one fixable item | `validate_scan` (20) | no |
| [`semgrep`](#semgrep) | `command` | a code-level security scan in a container, by default with the OWASP Top Ten ruleset | `validate_scan` (30) | no |
| [`gitleaks`](#gitleaks) | `command` | a secret scan in a container: the working tree and the commits of the cycle; every finding is an item (remove and rotate) | `validate_scan` (25) | no |
| [`trivy-fs`](#trivy-fs) | `command` | the known vulnerabilities of the dependencies from the lock files, in a container; a fixable vulnerability at or above the threshold is an item | `validate_scan` (40) | no |
| [`zap`](#zap) | `command` | OWASP ZAP baseline (passive) against a running instance, in a container; a `FAIL`-level alert is an item | `after_deploy` (10) | no |
| [`mcp`](#mcp) | `mcp` | calls to one or more tools of an MCP server, at most `max_calls` times, by the instance's task | none | yes (no instance) |
| [`knowledge-base`](#knowledge-base) | `mcp` | the company knowledge base over MCP: on the source anchors it reads the knowledge base and the pages given for the cycle as the phase's source (`kb-sources.md`), on the question anchor it answers the brainstorm's questions (`kb-answer.md`), on `validate_scan` it measures the cycle's change against the company standards | the question anchor, the five source anchors (20) and `validate_scan` (40) | no |
| [`agent`](#agent) | `agent` | a read-only subagent with the instance's task | none | yes (no instance) |
| [`webhook`](#webhook) | `command` | a message to a Slack or Teams webhook | none (for the 09 `after` anchors) | no |
| [`jira`](#jira) | `command` | reading a Jira issue (the cycle's issues with an epic's children or the linked issues), a comment, a status change — on the cycle's anchors on every issue of the cycle; the reader answers the brainstorm's questions too | none | no |
| [`confluence-docbridge`](#confluence-docbridge) | `command` | the bridge between the repository and Confluence, one instance per role, one shared token: `design-input` — the LLD / HLD page live as the source of the planning phases (no copy enters the repository), and a Confluence search for the brainstorm's questions; `doc-sync` — the generated documents (optionally the test inventory's category summaries too) in the plugin's own folders under the project's folder, each page updated in place; never on CI | none (the role gives it: `design-input` — the brainstorm's question anchor, the planning source anchors and `before_doc_sync`; `doc-sync` — `after_doc_sync` (50)) | no |
| [`testmo`](#testmo) | `command` | the validation's JUnit results as Testmo automation runs, the test inventory's `TI-…` items as Testmo test cases per category, the results linked to them, the `TG-NN` groups of a cycle's manual test plan as manual test cases | none (`results` → `after_validate`, `cases` → `after_manual_test_plan` + `after_doc_sync`) | no |

The subsections list the important keys of `plugin_settings`; the full list and the defaults are in the plugin's `plugin.json`, the questions in its `setup.json` (their texts in `lang/<language>/setup.json`). For each of them `check` runs at the end of the setup (`./alespec plugin check <instance>`, that is `plugin-run.py --check <instance>`).

<a id="sonar"></a>

### `sonar-local`

**What it is for.** Sonar code analysis (SonarQube Community) in the framework's own container: one container per project, labelled `ale-spec.managed=local`, with a persistent named volume, only on `127.0.0.1:<port>`, without a token (token-less analysis is granted with SonarQube's factory `admin:admin` account). The validation starts it (creates it if it does not exist) and stops it at the end — only one it started itself. This is the project's default code analyzer (`01-sonar-local`). **`podman` or `docker` is needed.**

**Anchor.** `run: validate_scan` (10), `teardown: after_validate` — the teardown deletes the cycle's Sonar project (`<key>-cycle-NN`) and stops the container if this plugin started it. If the validation runs again in the same cycle (for example the PR round on the developer's machine), the baseline scan runs again (a few minutes).

**`plugin_settings`:**

| key | default | meaning |
|---|---|---|
| `runtime` | `auto` | `auto` (`podman`, then `docker`) · `podman` · `docker` |
| `project_key` | empty (= the project folder's name) | the base key; per cycle it becomes `<project_key>-cycle-NN` |
| `scanner_command` | the official scanner container | the scanner command, with placeholders: `{sonar_url}`, `{sonar_key}`, `{scan_dir}`, `{runtime}` ([below](#sonar-scanner)) |
| `skip_in_ci` | `true` | `SKIPPED` in the CI (in the CI `sonar-remote` usually analyses) |
| `image` | `docker.io/library/sonarqube:community` | the SonarQube image |
| `blocking_severities` | `BLOCKER`, `CRITICAL`, `MAJOR` | these severities become items |
| `startup_timeout`, `analysis_wait` | 300, 300 | seconds to wait for the server to start, and for an analysis to be processed |

**Secret:** none. **Machine state:** the free port (9100–9399), the container and the volume name are chosen by the first run and kept in the project's `.alespec-env/local/<instance>.json` — machine state, not the config; the `local/` folder hides itself from git. So you never give a port or a container name.

**A ready instance:**

```json
{
  "plugin":   "sonar-local",
  "enabled":  true,
  "run":      [ { "point": "validate_scan",  "priority": 10 } ],
  "teardown": [ { "point": "after_validate", "priority": 10 } ],
  "timeout":  3600,
  "plugin_settings": { "runtime": "auto", "project_key": "shop", "skip_in_ci": true }
}
```

**An unlabelled local Sonar** (for example a `sonarqube` container started by hand some time ago) is not `sonar-local`'s — the plugin never starts, stops or deletes one. If you want to use it, it is a `sonar-remote` instance, with a token.

### `sonar-remote`

**What it is for.** Sonar code analysis on an **existing** server — a company SonarQube, SonarCloud, or a server running under a path prefix (for example `https://k8s.example.com/sonar`). The plugin neither starts, stops nor deletes anything on the server.

**Every analysis goes into the configured project** (`project_key`) — on the developer's machine and in the CI alike; the rounds are told apart on the Sonar *Activity* page by their label (`sonar.buildString`: `cycle-NN/validate/round-NN`, the baseline scan `cycle-NN/base/<commit>`). On a server without branch analysis (Community) this means: while a cycle runs, the project shows the cycle's branch, not the main branch, and two cycles analysed in parallel overwrite each other's last analysis.

**Anchor.** `run: validate_scan` (10); no teardown.

**`plugin_settings`:**

| key | meaning |
|---|---|
| `scheme`, `host`, `port`, `path_prefix` | the address: `https` (default) or `http`; the host name — or the pasted address of any Sonar page: `./alespec plugin setup` takes the host from it, and fills the scheme, the port, the prefix (and `project_key` from the address's `id=` parameter); the port only if it is not the scheme's default (443 / 80); the prefix if the server runs under a path (`/sonar`) — then the address is `<scheme>://<host>:<port>/sonar` |
| `project_key` | the key of the project — every analysis goes here (on the developer's machine and in the CI alike; in the CI of a paid edition a pull request analysis); the setup recommends `sonar.projectKey` of `sonar-project.properties`, without it the project folder's name |
| `organization` | only for SonarCloud (or if the server asks for it) |
| `token_env` | the **name** of the variable holding the token, for example `SONAR_REMOTE_TOKEN` |
| `scanner_command` | the scanner command, as for `sonar-local`; the token reaches the scanner in the `SONAR_TOKEN` environment variable (in a container `-e SONAR_TOKEN`), never on the command line |
| `only_in_ci`, `skip_in_ci` | where it runs: both `false` by default (it runs everywhere) |
| `blocking_severities`, `analysis_wait` | as for `sonar-local` |

**Secret:** the token (`token_env`), in a file of `.alespec-secrets/`, for example `SONAR_REMOTE_TOKEN=<token>`; in the CI a secret of the CI platform under the same name (`SONAR_TOKEN` is accepted as a fallback). There is no password setting: if you only have a user name and a password for the server, generate a token on the Sonar UI (*My Account → Security*).

**A ready instance** (on the developer's machine `01-sonar-local`, in the CI this one):

```json
{
  "plugin":   "sonar-remote",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 10 } ],
  "teardown": [],
  "timeout":  3600,
  "plugin_settings": {
    "scheme": "https", "host": "sonar.example.com", "port": "", "path_prefix": "",
    "project_key": "shop", "organization": "",
    "token_env": "SONAR_REMOTE_TOKEN",
    "only_in_ci": true
  }
}
```

**Switching `sonar-local` → `sonar-remote`** is replacing an instance: `install-plugin.sh sonar-remote` (the code, if not there yet) → `./alespec plugin setup sonar-remote` (the address, the key, the name of the token's variable; `check` at the end) → disable or delete `01-sonar-local` (`./alespec plugin disable 01-sonar-local` or `delete 01-sonar-local`) → if the local code is no longer needed, `install-plugin.sh --uninstall sonar-local`. The instance goes **before** the code, otherwise the validation stops with "the code is missing".

<a id="sonar-common"></a>

### Sonar in common

This applies to both Sonar plugins alike.

<a id="sonar-scanner"></a>

**The scanner command — what the plugin gives, what the project gives.** The plugin is language-neutral: it neither knows nor checks the language settings.

| who gives it | what |
|---|---|
| **the plugin** | the address and the key (the `{sonar_url}` and `{sonar_key}` placeholders), the organization, in the CI the three PR switches, outside the CI `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion`; `sonar.exclusions`: the project's own exclusions (from `sonar-project.properties` and the scanner command), `specs/**` (the cycle folders: documents, evidence, copied reports) and the git-ignored paths (for example `target/**`) — without SCM the scanner does not read `.gitignore` and would analyse the build output too (the server-side `sonar.global.exclusions` does not work from the command line); the evaluation of the Quality Gate |
| **the project** | where the sources and the tests are, the compiled classes, the path of the coverage report, the exclusions, the language version — Sonar's own `sonar.*` settings, in `sonar-project.properties`, in the build file or as `-D` switches of the command |
| **the Sonar server** | the Quality Gate (for example the coverage threshold on new code) and the Quality Profile |

**Never write an address, a key or a token into the command**: the plugin fills in the placeholders for the run (`{scan_dir}` is the project root, a clean clone for the baseline scan; `{runtime}` is `podman` or `docker`). An address written in would analyse against the wrong server in the CI. Per language:

**Python** — with the scanner container, the settings in the command (or in `sonar-project.properties`):

```text
{runtime} run --rm --network=host -v "{scan_dir}:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url} -Dsonar.sources=src -Dsonar.tests=tests -Dsonar.python.version=3.12 -Dsonar.python.coverage.reportPaths=coverage.xml
```

(With `sonar-remote` the container gets the token with `-e SONAR_TOKEN`.)

**Java, Maven** — the command is `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`, the settings in `pom.xml`:

```xml
<properties>
  <sonar.coverage.jacoco.xmlReportPaths>target/site/jacoco/jacoco.xml</sonar.coverage.jacoco.xmlReportPaths>
  <sonar.exclusions>**/generated/**</sonar.exclusions>
</properties>
```

**Java, Gradle** — the command is `./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`, the settings in `build.gradle`:

```groovy
plugins { id "org.sonarqube" version "<version>" }
sonar {
  properties {
    property "sonar.coverage.jacoco.xmlReportPaths", "build/reports/jacoco/test/jacocoTestReport.xml"
  }
}
```

**Java, with `sonar-scanner-cli`** — here `sonar.java.binaries` (for example `target/classes`) is mandatory: the Java analysis looks at the compiled classes too.

**Node.js / TypeScript** — with the scanner container, the settings in `sonar-project.properties`:

```properties
sonar.sources=src
sonar.tests=src
sonar.test.inclusions=**/*.test.ts,**/*.spec.ts
sonar.exclusions=**/node_modules/**,dist/**
sonar.javascript.lcov.reportPaths=coverage/lcov.info
```

On an SELinux machine the volume must be `":/usr/src:z"`. `./alespec plugin setup` proposes the command from the repository's structure (the Maven form next to `pom.xml`, the Gradle form next to `build.gradle`); it is a proposal, not a machine-checked recipe — the first validation shows whether it is right.

<a id="sonar-coverage"></a>

**Tests and coverage.** **Sonar runs no tests:** it reads the code and loads the reports the tests have *already produced*. The order in a validation round: quick tests (if the command also writes a coverage report, it is produced here) → the `validate_scan` anchor (the scanner reads the sources and the finished report) → heavy tests (their coverage does not reach Sonar). So coverage is decided in two places, and the two must match:

- **the test command writes** the report (the test execution table of `conventions.md`) — for example `python3 -m pytest --cov=src --cov-report=xml:coverage.xml`, `mvn test jacoco:report`, `jest --coverage`;
- **the Sonar setting reads** it — `sonar.python.coverage.reportPaths`, `sonar.coverage.jacoco.xmlReportPaths`, `sonar.javascript.lcov.reportPaths`.

If the report is missing or on a wrong path, Sonar sees `0%` coverage, and the coverage condition of the Quality Gate fails (a `qg:new_coverage` item). When the scanner's output says it loaded no report at all, the plugin says so in the item: it is a configuration gap, not missing tests, and the fix is producing the report in the quick row and giving its path in the project's Sonar settings; the item also names the gap it sees in the build file (for example a JaCoCo `report` goal bound to `verify`, which the quick `mvn test` does not reach), and the fix is checked with the quick test command, not with `verify`. **A small change:** Sonar does not apply the coverage and duplication conditions to fewer than 20 new lines — the Quality Gate is then OK whatever the coverage is; the plugin's answer and `sonar-report.md` say so, so that a green gate is not read as covered code. Because the coverage of the heavy tests does not reach Sonar, code that only an integration test covers (an HTTP endpoint, for example) needs a quick test too (in Spring Boot, for example, a `@WebMvcTest`). An old report is loaded too; the plugin notices it: when the report (on its given path, or in the scanner's default place) is older than the round's start, the coverage item and the report name it — the quick row must produce it before the scan. **It shows up at setup already:** `plugin-run.py --check <instance>` (run at the end of `./alespec plugin setup`) reads the build file to see whether the quick test run writes the report — in Maven the JaCoCo `report` goal bound to the `test` phase (its own phase is `verify`, which `mvn test` does not reach), or a quick row that asks for `jacoco:report`; in Gradle `finalizedBy jacocoTestReport`; without a build file, that the first cycle must build it so —, and whether the scanner CLI knows the test folders (`sonar.tests` in `sonar-project.properties` — it does not read the `sonar.*` properties of the build file; without it the test code counts as uncovered product code, and the coverage stays low even with a report), and it names the gap in a `⚠ coverage:` part (not a failure); the coverage item of a run names the same gap. **A scanner in a container and absolute paths:** the scanner sees the project as `/usr/src`; if the report holds the machine's absolute paths (the XML report of `coverage.py` does by default), the coverage is missing. In a Python project the fix is relative paths: in `.coveragerc` under `[run]` `relative_files = True`, in `pyproject.toml` under `[tool.coverage.run]` `relative_files = true`.

<a id="sonar-new-code"></a>

**"New code".** In every run the plugin reads the Quality Gate and the new-code findings of **the analysis just uploaded** (it waits until the server has processed it). What "new code" is:

- **On the developer's machine** `sonar-remote` analyses into the configured project, `sonar-local` into a separate Sonar project per cycle (`<key>-cycle-NN`, in its own container); within a cycle the rounds' analyses build on each other. **Before the cycle's first analysis a baseline scan runs** (for `sonar-remote` the `baseline.json` marker of the round folder says whether the cycle had one already) from the cycle's starting commit (the common point with the main branch), in a separate local clone — with both plugins. Every such scan runs with `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion`, so "new code" is exactly the cycle's change, and the new-code conditions of the first round are not empty either. The baseline scan's clone has no coverage report — only the starting state is needed there.
- **`sonar-local`** deletes the cycle's project in its `after_validate` teardown; **`sonar-remote`** deletes nothing — you can delete the trial projects by hand on the Sonar UI.
- **In the CI a pull request analysis** runs, with the constant key, without a baseline scan: the reference is the main branch's analysis on the server, which the project's own CI has to produce. **Against a Community server** (its edition does not allow the pull request analysis) the CI analyses as on the developer's machine too: into the configured project, with a baseline scan.

**The items.** `FAIL_FIXABLE` for every finding of a blocking severity on new code (`id`: `<rule>:<file>:<Sonar's line hash>` — independent of the line number) and for every failed Quality Gate condition (`id`: `qg:<metric>`). The report is in the instance's `out_dir`: `sonar-report.md` (the Quality Gate, the failed conditions, the open findings by severity). The fixer gets it: switching off the rule, silencing the line with `NOSONAR` or weakening the Sonar settings is not a fix.

<a id="sonar-ci"></a>

**The central CI.** In the CI (`CI=true`) `sonar-remote` reads the CI variables, and they override the config: `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` and the token (`token_env`, `SONAR_TOKEN` as a fallback). On GitHub: *Settings → Secrets and variables → Actions* — the three variables on the **Variables** tab, the token on the **Secrets** tab; all bound into the job's `env:` block. The analysis is a pull request analysis: the plugin adds the three PR switches (`sonar.pullrequest.key`, `.branch`, `.base`) from `AS_PR_ID`, `AS_HEAD_REF` and `AS_BASE_REF`. The project must already exist on the server with the constant key, and on SonarCloud the automatic analysis must be switched off (*Administration → Analysis Method*). The CI preflight (`plugin-run.py --preflight`) reports a missing variable before the expensive agent run. The usual company setup: `01-sonar-local` on the developer's machine (`skip_in_ci: true`), a `sonar-remote` instance in the CI (`only_in_ci: true`). The details and the pipeline samples: [Centralized CI — Sonar in the central CI](centralized-ci.md#sonar-in-the-central-ci).

<a id="sonar-errors"></a>

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no `podman` / `docker` (`sonar-local`) | the local container needs a container runtime | install one, or switch to `sonar-remote` ([above](#sonar-remote)) |
| `FAIL_FATAL`: the server did not start in time (`sonar-local`) | the first start (pulling the image, starting the server) is slow, or memory is short | run again; on a slow machine raise `startup_timeout` (`./alespec plugin update 01-sonar-local`) |
| `FAIL_FATAL`: the server is unreachable, or `401` (`sonar-remote`) | a wrong address, the server is down, the token is missing or lacks the right | test the address: `curl <scheme>://<host>:<port><prefix>/api/system/status` → `UP`; the token in `.alespec-secrets/` under the `token_env` name |
| `404` from the API, although in the browser Sonar lives at `…/sonar` | the server runs under a path prefix, `path_prefix` is empty (the setup finds it by itself from the host — unless probing is off or the server was unreachable then) — the `check` then also tries the host's usual prefixes (`/sonar`, `/sonarqube`), and names the one where Sonar answers | `path_prefix: "/sonar"` (`./alespec plugin update <instance>`; no prefix in the host or the port) |
| `FAIL_FATAL`: the scanner returned a non-zero code | the scanner command or the project-side setting is wrong (for Java often `sonar.java.binaries`) | the scanner's log in the instance's `out_dir`; fix the command: `./alespec plugin update <instance>` |
| a `qg:new_coverage` item although there are tests | Sonar does not see the coverage: the test command writes no report, writes it elsewhere, or with absolute paths | see [above](#sonar-coverage) |
| `404` for the project in the CI | for a PR analysis the project must exist with the constant key; a private project answers `404` to an unauthorized request too | `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` and the token's rights |
| `SKIPPED`: "only in CI" / "skipped in CI" | by its `only_in_ci` / `skip_in_ci` setting the instance does not run in this place | intended; if it must run here, `./alespec plugin update <instance>` |
| the teardown warns: the cycle's key cannot be deleted (`sonar-local`) | the container's admin password was changed | if the container's content is not needed, delete it with its volume (the plugin creates it again), or add it as `sonar-remote`, with a token |

### `command`

**What it is for.** The general plugin. It runs one command line from its settings, in the project root, by the system shell (pipes and `&&` work). Exit code `0` → `PASS`; anything else → `FAIL_FIXABLE` with one item, the full output in the `command-output.log` report. A linter, a type check, `npm audit`, the project's own script belong here — and an e-mail notification (`msmtp`, `sendmail`). One instance = one command: a linter and a type check need two instances.

**Anchor.** `validate_scan` (20) by default; it can be bound to any anchor. **The quick checks of the `implement` phase** (lint, type check, a quick secret scanner) are `command` instances at the `implement_check` anchor — `06` runs them after its tests and fixes a failure itself; an e-mail can be bound to the 09 `after` anchors. Two placeholders in the command: `{out_dir}` (the instance's output folder, relative to the project root — it may write a report there) and `{cycle}` (the cycle id, `cycle-NN`; empty in `small-change`). The quick checks of the `implement` phase are still in the static table of `conventions.md` ([conventions.md](conventions.md)).

**`plugin_settings`:** `cmd` (required — the command must not change files, an `--fix`-like switch does not belong in it: the fix loop works on the items), `teardown_cmd` (optional: the teardown's command, if the instance is bound to a teardown too), `cwd` (optional: the working directory relative to the project root — for example `frontend`; empty = the root; `{out_dir}` is then an absolute path; a `planned — <command>` `cmd` is a build not built yet: `check` is green, the run is `FAIL_FATAL`), `skip_in_ci` / `only_in_ci` (both `false` by default, never both `true`).

**Secret:** the command inherits the environment; if it needs a token, that goes into `.alespec-secrets/` under the proposed name (for example `LINT_TOKEN`), and the command refers to the variable. Never a value in the config.

**A ready instance:**

```json
{
  "plugin":   "command",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": { "cmd": "npm run lint", "skip_in_ci": false, "only_in_ci": false }
}
```

The item's `id` is `cmd:<instance>:<8 hex of the command line's sha1>`: it depends on the instance and the command, not on the output, so the same failing command gets the same id in every round.

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no `cmd` | the instance's setup is incomplete | `./alespec plugin update <instance>` |
| `check` is `FAIL_FATAL`: the program is not found | the command's first word is not on `PATH` and is not a path in the project | install the tool, or change the command |
| `FAIL_FATAL`: timeout | the command runs longer than the `timeout` (1800 s by default) | raise the config's `timeout` field, or use a faster command |
| the fix loop stops on the same item | the command still fails after the fix | `command-output.log` in the instance's `out_dir`; if the error is not in the code (environment, network), it is not a code bug |

### `semgrep`

**What it is for.** A code-level security scan with [Semgrep](https://semgrep.dev), in a container (`podman`, then `docker`), by default with the **OWASP Top Ten** ruleset (`p/owasp-top-ten`). The findings at or above the threshold in the SARIF output become items; the ones below appear only in the report. (The OWASP Top 10 is a list, not a tool: at code level Semgrep measures it.)

**Anchor.** `validate_scan` (30).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (default `docker.io/semgrep/semgrep`; for a mirror or a pinned version), `config` (one or more rulesets or local rule files — a language pack next to it is worth it, for example `p/python`, `p/javascript`, `p/java`), `threshold` (`critical` · `high` · `medium` · `low` · `info`, default `high` — a lower threshold means more fix rounds), `exclude` (paths to skip: generated code, vendored libraries — never exclude source code to make it green), `command` (optional: an own command instead of the container, which writes SARIF to the path in `AS_SEMGREP_SARIF`; the ruleset is in `AS_SEMGREP_CONFIG`).

**Secret:** none.

**A ready instance:**

```json
{
  "plugin":   "semgrep",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 30 } ],
  "teardown": [],
  "timeout":  1800,
  "plugin_settings": {
    "runtime": "auto", "config": ["p/owasp-top-ten", "p/javascript"],
    "threshold": "high", "exclude": ["dist/", "vendor/"]
  }
}
```

The item's `id` is `semgrep:<rule>:<path>:<fingerprint>` (from the SARIF fingerprint, independent of the line; without one, with the line).

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no `podman` / `docker` | the container needs a runtime — on the CI runner too | install one, or give a local `semgrep` in the `command` key |
| `FAIL_FATAL`: no readable SARIF | the image cannot be pulled (network, mirror), or the own command wrote no SARIF | the run's log in the report; fix `image` or `command` |
| too many items, many fix rounds | the threshold is low, or generated code is scanned too | raise `threshold` or extend `exclude` — when justified, not to get green |

### `gitleaks`

**What it is for.** A secret scan (a token, a key, a password in the code) with [Gitleaks](https://github.com/gitleaks/gitleaks), in a container (`podman`, then `docker`): the **working tree** (only the files git tracks or could track — the gitignored `.alespec-secrets/` is where a secret belongs, not a finding) and the **commits of the cycle** (from the cycle's base commit to its head). Every finding is a fixable item: the fix is to **remove the secret and rotate it** — a secret that reached a commit stays in the history, so it is compromised.

**Anchor.** `validate_scan` (25).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (default `docker.io/zricethezav/gitleaks`), `config` (optional: the path of a `.gitleaks.toml` in the project — own rules, a justified allowlist for known test values), `scan_commits` (default `true`; with `false` the working tree only), `command` (optional: an own command instead of the container, which writes the Gitleaks JSON report to the path in `AS_GITLEAKS_REPORT`; the mode is in `AS_GITLEAKS_MODE` — `dir` / `git` —, the commit range in `AS_GITLEAKS_LOG_OPTS`).

**Secret:** none.

**A ready instance:**

```json
{
  "plugin":   "gitleaks",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 25 } ],
  "teardown": [],
  "plugin_settings": { "runtime": "auto", "scan_commits": true }
}
```

The item's `id` is `gitleaks:<rule>:<file>:<fingerprint>` — the fingerprint is a hash of the secret itself (not the secret), so it does not depend on the line or the commit: the same secret in the working tree and in a commit is one item. **The secret value goes neither into the answer nor into the output folder:** Gitleaks' raw report goes into a temporary folder outside the project, and only its copy without the secret stays.

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no `podman` / `docker` | the container needs a runtime — on the CI runner too | install one, or give a local `gitleaks` in the `command` key |
| the item stays after the secret is deleted | the secret is in a commit of the cycle, in the history | rotate the secret (the new value into `.alespec-secrets/`), and rewrite the cycle branch before the merge; a human decision |
| a false finding on a test value | a deliberate, non-secret pattern | a `.gitleaks.toml` allowlist, with a reason (`config`) — never for a real secret |

### `trivy-fs`

**What it is for.** The known vulnerabilities of the dependencies with [Trivy](https://trivy.dev) (`trivy fs`, vulnerabilities only), in a container (`podman`, then `docker`), from the project's lock files (`package-lock.json`, `poetry.lock`, `go.sum`, `pom.xml`, `Cargo.lock` …). A vulnerability at or above the threshold — by default only one that already has a fixed version — is a fixable item: the fix is upgrading the package.

**Anchor.** `validate_scan` (40).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (default `docker.io/aquasec/trivy`), `threshold` (`critical` · `high` · `medium` · `low` · `unknown`, default `high`), `ignore_unfixed` (default `true`: a vulnerability without a fixed version only in the report; with `false` it is an item too, and a human decides about it), `skip_dirs` (folders to skip: vendored or generated trees — never skip the project's own lock file to get green), `cache_volume` (the container volume of the vulnerability database, default `alespec-trivy-cache`; empty: every run downloads it again), `command` (optional: an own command instead of the container, which writes the Trivy JSON report to the path in `AS_TRIVY_REPORT`).

**Secret:** none. Trivy downloads its database from the network on the first run.

**A ready instance:**

```json
{
  "plugin":   "trivy-fs",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": { "threshold": "high", "ignore_unfixed": true, "skip_dirs": ["examples/"] }
}
```

The item's `id` is `trivy:<CVE>:<package>:<lock file>` — it does not depend on the installed version, so the item keeps its id until the upgrade removes it.

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no readable report | the image or the database cannot be downloaded (network, mirror) | the run's log in the report; point `image` to a mirror, or a local `trivy` in the `command` key |
| the item stays after the upgrade | the lock file did not change (only the manifest) | upgrade with the package manager so the lock file changes too |
| a critical vulnerability without a fix | with `ignore_unfixed: true` it stands only in the report | a human decides: another package, a workaround, or accepting the risk |

### `zap`

**What it is for.** The **baseline** scan of [OWASP ZAP](https://www.zaproxy.org) — passive: spidering and passive rules, no attack — in a container (`podman`, then `docker`), against a **running** instance. A `FAIL`-level alert is an item: a missing security header, an unsafe cookie, an information leak.

**Anchor.** `after_deploy` (10) — after the deployment of `merge-deploy-test`, after the green health check, before the dev test, **per deployment** (`attempt-NN/`), and once more after the green fix loop, against the fixed instance. At this anchor every `FAIL_*` is a stop: a human decides.

**`plugin_settings`:** `target_url` (**required**: the address of the running instance — `./alespec plugin setup` recommends the address in the deploy section of `conventions.md`; empty, the `check` is `FAIL_FATAL`), `fail_risk` (`high` · `medium` · `low` · `informational` · `none`, default `high`: an alert of at least this risk is `FAIL`-level even without a rules file; `none` = only the rules file decides), `rules_file` (optional: a ZAP baseline rules file in the project, with `<rule id> TAB <IGNORE|WARN|FAIL>` lines — `zap-baseline.py -g` generates one; its `FAIL` rule is an item, its `IGNORE` rule never), `spider_minutes` (default 1), `network` (default `host`, so a target running on `localhost` is reachable; empty for the runtime's default network), `runtime`, `image` (default `ghcr.io/zaproxy/zaproxy:stable`), `command` (optional: an own command instead of the container, which writes the ZAP JSON report to the path in `AS_ZAP_REPORT`; the target is in `AS_ZAP_TARGET`).

**Secret:** none.

**A ready instance:**

```json
{
  "plugin":   "zap",
  "enabled":  true,
  "run":      [ { "point": "after_deploy", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": { "target_url": "https://dev.example.com", "fail_risk": "high", "network": "" }
}
```

The item's `id` is `zap:<rule id>` (the ZAP rule); the item's text lists the first affected URLs.

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: no `target_url` | the instance is not set up | `./alespec plugin update <instance>` — the address of the running instance |
| `FAIL_FATAL`: no readable report | the target is not reachable from the container, or the image cannot be pulled | the `network` (`host` for a local target), the address, the mirror |
| too many items | a low `fail_risk` | raise `fail_risk`, or justified `WARN` / `IGNORE` rows in a rules file — not to get green |

### `mcp`

**What it is for.** The general MCP plugin. The session's model calls one or more tools of an MCP server (for example a search and a page fetch), at most `max_calls` times in one run, puts the arguments together by the instance's task (`instructions.md`), and translates the replies into the contract's answer. One MCP call differs from another only in its settings (which server, which tools, how to read the reply), so it needs no new plugin; the factory `mcp` is installed by default, without an instance. For reading the company knowledge base and for a review against the company standards, use the [`knowledge-base`](#knowledge-base) plugin with its built-in task, not `mcp`. **It runs only where a model runs:** in the CI (`--no-model`) it is `SKIPPED`. The result is not deterministic — that is the nature of the `mcp` and `agent` types.

**Anchor.** No default binding; typically `validate_scan` (the problems found go to the fix loop), for a document or rule source (for example a Confluence space) a source anchor: `cycle_open_sources` (the cycle's input: the given pages, the source of the roadmap block), `spec_sources` (business requirements), `plan_code_sources` (design rules), `plan_test_sources` (test-writing rules), `implement_sources` (coding and comment rules) — for a Confluence knowledge base, though, use the [`knowledge-base`](#knowledge-base) plugin, which has its own default binding.

**`plugin_settings`:** `server` (the server's name in the platform's settings), `tools` (the list of tools that may be called, for example a search and a page fetch), `tool` (the short form for a single tool; when both are set, `tools` is valid), `max_calls` (the most calls in one run, a retry counts as a call; default 10), `check_tool` (optional: a cheap tool that proves the server works), `instructions` (the task file's name, default `instructions.md`), `skip_in_ci` (default `false`; with `true` it is `SKIPPED` in a CI run without a model call — [The anchors in the central CI](#ci-after-merge)), and the instance's own values (a notebook's address, a focus), which `instructions.md` refers to by name.

**The run.** The model saves every raw reply as a report, numbered in call order: `mcp-reply-1.md`, `mcp-reply-2.md`, … (`.json` if the reply is JSON), and lists them all in `reports`. Reaching `max_calls` is not an error: the model works from what it has read so far, and a `warnings` line says that the limit was reached and what was left unread. **The model checks the settings, not the runner:** an empty `server`, neither `tool` nor `tools`, an invalid `max_calls` (not a positive whole number), or a listed tool that is not visible in the session → `FAIL_FATAL`. The `check` verifies that every element of `tools` is visible. `tools` and `max_calls` exist from version 1.1.0 of `mcp`; an existing instance with one `tool` runs as before.

**Secret:** none — the login belongs to the server. MCP needs no token: the developer signs in once with their own account (OAuth) on the MCP server, and nothing goes into `.alespec-secrets/`. You add the MCP server in the platform's settings (on Claude Code in the project's `.mcp.json` or in the user settings; on the other platforms: [Agent-specific integration](platform-integration.md#mcp-servers)); the plugin does not start it. **The plugin checks it in the setup, right after the server's name** (its `prereq.py`; before the tools question; for `knowledge-base` the default name is `atlassian`), on the agent chosen for the setup, with the agent's own command line: `claude mcp list` (added, signed in or *needs authentication*), `codex mcp list` (the sign-in state), `copilot mcp list` (added only — Copilot shows no sign-in state there; on request — `t` — one Copilot call tests it by calling a tool of the server, about 10–30 s; the others cannot be checked from the command line). If something is missing, it prints the steps (adding the server — for Atlassian with `https://mcp.atlassian.com/v1/mcp` —, and signing in), to be done in another terminal in the project root, and waits: Enter checks again, `s` skips it to do later — both the adding and the sign-in (the instance is set up, it works once these are done; the closing lines remind of it with `./alespec plugin check <instance>`), `q` quits. Only in a terminal: the non-interactive setup (`--yes`, the model's) does not check. Whether the server works in the session is told by the instance's `check` (by calling `check_tool`, if set). Because the login is personal and does not exist in CI, such an instance should have `skip_in_ci: true` (for `knowledge-base` this is the default).

**For the company knowledge base, `knowledge-base`.** `mcp` ships no ready task file: the task is written in the instance's `instructions.md`, which `./alespec plugin setup` writes with the model from the developer's sentences (the `file:instructions` question) — as a fallback from the template of `setup.json`, with the sentences. For reading the company knowledge base and the pages given for the cycle, and for a review against the company standards, the interview recommends the factory [`knowledge-base`](#knowledge-base) plugin: its task is in its code, it knows where to bind itself, and it is updated with the framework. Tool names differ between MCP servers: list the server's tools during the setup and use those.

**Example — `05-notebooklm-review`:** the team's architecture and security guidelines are in a NotebookLM notebook; the instance asks whether the cycle's change breaks one of them.

```json
{
  "plugin":   "mcp",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 30 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "notebooklm", "tool": "ask_question", "check_tool": "get_health",
    "instructions": "instructions.md",
    "notebook_url": "https://notebooklm.google.com/notebook/<id>",
    "focus": "architecture and security guidelines"
  }
}
```

`.alespec-plugins/instance/05-notebooklm-review/instructions.md` (in English; `./alespec plugin setup` writes it with the model from the developer's sentences — as a fallback from the template of `setup.json`, putting the sentences into the *Task* part):

```markdown
# 05-notebooklm-review — MCP task

## Task
Ask the team's NotebookLM notebook whether the cycle's change breaks one of our
architecture or security guidelines.

## Arguments
Call `ask_question` on `notebooklm` with:
- `notebook_url`: the `notebook_url` setting;
- `question`: "Does this change violate any of our <focus>? Answer NONE or list each
  violated guideline by its title." followed by a summary of
  `git diff <base_commit>..<head_commit>`.

## Reading the reply
- PASS when: the reply is NONE.
- FAIL_FIXABLE when: the reply names violated guidelines; one item per guideline.
- FAIL_FATAL when: the tool errors, the reply cannot be read, or login is missing.

## Stable item id
`nblm-` + a lowercase slug of the violated guideline's title.

## In CI
SKIPPED in CI (the message says why).

## Report
Save every raw reply as `mcp-reply-<n>.md` in the out_dir and list them all in `reports`.
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: "MCP server `<server>` is not available in this session" | the server is not added in the platform's settings, or the session started before it was added | add it (for example into `.mcp.json`), restart the session, then `./alespec plugin update <instance>` |
| `FAIL_FATAL`: "the instance has no MCP server / tool configured" | `server` is empty, or neither `tool` nor `tools` is set | `./alespec plugin update <instance>` |
| `FAIL_FATAL`: "max_calls must be a positive whole number" | `max_calls` is not a positive whole number | `./alespec plugin update <instance>` |
| `FAIL_FATAL`: "MCP tool `<tool>` is not available on `<server>`" | a listed tool is not among the server's visible tools (a typo, or the server names it differently) | `./alespec plugin update <instance>`, with the tool's name from the server's tool list |
| `FAIL_FATAL`: a login error with the server's message | the server's authentication expired | sign in again with your own account on the MCP server (OAuth; the framework stores no secret for it) |
| a `⚠ <instance>:` line: the `max_calls` limit was reached | the task needed more calls than the limit | if the unread part is needed, raise `max_calls` (`./alespec plugin update <instance>`) |
| `SKIPPED`: "no model in this context" | the anchor runs without a model (`after_merge` in the central CI) | intended; for notifications there a `command` / `webhook` instance is the right tool |
| the same problem comes back as a different item round after round | the stable-`id` rule of `instructions.md` depends on the reply's order or wording | build the `id` from the unchanging part (for example the guideline's title) |

<a id="knowledge-base"></a>

### `knowledge-base`

**What it is for.** The company knowledge base over an MCP server (for example the Atlassian, Notion or SharePoint MCP server): on the source anchors it reads the knowledge base and the pages given for the cycle as the phase's source, on the question anchor it answers the questions of `/as-brainstorm` from the knowledge base, and on `validate_scan` it measures the cycle's change against the company standards. Its type is `mcp`, but its task is not in an instance's `instructions.md`: it is in the plugin's own rule (`mcp.md`), per anchor. So no task file is needed, and the task is updated with the framework (a task copied into an instance would not be). Like every plugin of the `mcp` type, **it runs only where a model runs**, and its result is not deterministic.

**Where it reads from.** The knowledge base's address is the `conventions.md` line `**Company knowledge base:**` (in a Hungarian project `**Céges tudásbázis:**`; without the line the instance's own value, [The plugins' own lines](#own-lines)): the URL of the knowledge base on the instance's MCP server — a Confluence space or page, a Notion page, a SharePoint site, a wiki ([conventions.md](conventions.md)); if the line is missing or says `none`, there is no knowledge base. The pages given for the cycle are in the *Given pages* table of the cycle's `cycle-sources.md` ([Cycle artifacts](cycle-artifacts.md)). The address is the instance's answer, kept in its `to-conventions.json` ([The plugins' own lines](#own-lines)): if the space moves, `./alespec plugin update <instance> --set conventions:knowledge_base=<URL>` rewrites the instance and the line at once. Two places ask it: the plugin's own setup (*The knowledge base's root*), and `/as-project-setup references` — when the line is empty but a `knowledge-base` instance exists, it recommends the root of the instance's Confluence space (from `standard_pages`), and says that the line needs the URL, not whether the plugin stays.

**Anchor.** The default binding (`defaults.run` of `plugin.json`) is the question anchor of the brainstorm, the five source anchors and `validate_scan` — the plugin knows where to bind itself. `./alespec plugin setup` recommends it, and the developer may drop the anchors the knowledge base has nothing for.

| anchor | what it reads or measures |
|---|---|
| `brainstorm_sources` (20) | the pages the question names, or a search of the knowledge base with the question's terms — a short answer with its pages (`kb-answer.md`) for `/as-brainstorm` |
| `cycle_open_sources` (20) | of the given pages, those of phase `01`, and the knowledge base — the source of the roadmap block |
| `spec_sources` (20) | every given page, and the knowledge base's business rules and domain terms |
| `plan_code_sources` (20) | the knowledge base's design and architecture rules |
| `plan_test_sources` (20) | the knowledge base's test-writing rules |
| `implement_sources` (20) | the knowledge base's coding and comment standards |
| `validate_scan` (40) | the cycle's change (`git diff <base_commit>..<head_commit>`) against the company standards |

**On the source anchors** the report is `kb-sources.md`: per page the title, the URL, where it came from (`given page` / `knowledge base`) and what the page states for the cycle and the anchor's topic, in the page's own terms. The phase reads it as a source, and the document's Sources field names it; the raw replies sit next to it as `mcp-reply-<n>.md` (a long one shortened, its omissions marked). It reads at most 5 pages of the knowledge base per anchor. `PASS` if at least one page was read; `SKIPPED` if the anchor has neither a knowledge base nor a given page, or the search found nothing (the `message` says which terms were searched); a page that cannot be read is only a `warnings` line. If the source cannot be reached, the source anchor's usual question comes (retry · continue without the source · stop).

**On the question anchor** (`brainstorm_sources`) the report is `kb-answer.md`: first a short answer to the question, built only from what the pages state, each claim with its page; then per page the title, the URL and what it states that bears on the question. At most 5 pages; it says plainly when the pages do not answer the question. Every failure there is only a warning: the brainstorm goes on without the knowledge base ([The question anchor](#question-point)).

**The review (`validate_scan`).** The standards are the pages of `standard_pages`; if the list is empty, the plugin searches the knowledge base for the coding and comment standards (at most 5 pages, plus at most 3 more that a standard links as part of itself). It judges only the changed lines and the code they touch. One `FAIL_FIXABLE` item per rule and file: the rule in the page's words with the page's title, the file and what to change. The `id` is stable and starts with `kb-` (`kb-<the rule's slug>-<the file's path>`), so the fix loop sees the same item in every round. Neither a knowledge base nor `standard_pages` → `SKIPPED`. If the standards cannot be read (a tool error, the sign-in, access), `FAIL_FATAL`; that is why `./alespec plugin setup` recommends the framework field **`on_fatal: ask`** for the review: an expired sign-in does not stop the validation, the developer decides instead (retry · continue without this review · stop).

**`plugin_settings`:** `server` (the MCP server's name in the platform's settings, for Atlassian usually `atlassian`), `tools` (the tools that may be called: usually a search, for example a CQL search on Confluence, and a page fetch), `max_calls` (the most calls in one run, a retry counts as a call; default 10), `check_tool` (optional: a cheap tool that proves the sign-in works), `standard_pages` (optional: the URLs of the pages of the coding and comment standards for the review; named, they make the review more stable), `instructions` (default `instructions.md`; the file is optional and only adds the project's focus — search terms, spaces or pages to prefer, standards to stress —, it cannot widen the plugin's limits), `skip_in_ci` (default `true`).

**Secret:** none. As with `mcp`, the developer signs in once with their own account on the MCP server (OAuth), and nothing goes into `.alespec-secrets/`. You add the server in the platform's settings (on Claude Code in the project's `.mcp.json`; on the other platforms: [Agent-specific integration](platform-integration.md#mcp-servers)), then start a new session; the plugin does not start the server. The sign-in is personal and does not exist in CI: so `skip_in_ci: true` is the default, and the review runs in the local validation.

**The `check`.** The runner's `--check` only prints that the model does it. The model checks, by the plugin's rule, the settings (`server`, at least one tool, a valid `max_calls`) and the `conventions.md` line — if it is missing, that is only a `⚠` line: the source anchors then read only the given pages, and the review needs `standard_pages` —, calls `check_tool` if set, and checks that every element of `tools` is visible in the session. It does not change the config.

**Installing:** not part of the base install: `./install-plugin.sh knowledge-base --path <project>`, then in the project `./alespec plugin setup knowledge-base`. The whole Atlassian setup: [Recipe: Atlassian setup](#atlassian-setup).

**A ready instance:**

```json
{
  "plugin":   "knowledge-base",
  "enabled":  true,
  "on_fatal": "ask",
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "implement_sources", "priority": 20 },
                { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "atlassian",
    "tools": ["searchConfluence", "getConfluenceContent"],
    "max_calls": 10,
    "check_tool": "",
    "standard_pages": ["https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>"],
    "instructions": "instructions.md",
    "skip_in_ci": true
  }
}
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: "MCP server `<server>` is not available in this session" | the server is not added in the platform's settings, or the session started before it was added | add it (for example into `.mcp.json`), restart the session, sign in, then `./alespec plugin update <instance>` |
| `FAIL_FATAL`: "the instance has no MCP server / tool configured" | `server` is empty, or the `tools` list is empty | `./alespec plugin update <instance>` |
| `FAIL_FATAL`: "MCP tool `<tool>` is not available on `<server>`" | a listed tool is not among the server's visible tools (for example an old Atlassian `/v1/` tool name: `searchConfluenceUsingCql`, `getConfluencePage`) | `./alespec plugin update <instance>`, with the tool's name from the server's tool list |
| `FAIL_FATAL`: a login error with the server's message | the server's authentication expired | sign in again with your own account on the MCP server, then answer the phase's question with retry |
| `SKIPPED`: "no company standard to review against" | `conventions.md` has no knowledge base line, and `standard_pages` is empty | `./alespec plugin update <instance> --set conventions:knowledge_base=<URL>` (it writes the `**Company knowledge base:**` line too), or `standard_pages` (`./alespec plugin update <instance>`) |
| a source anchor is `SKIPPED`, the `message` names the terms searched | the knowledge base has no page for the topic, or the search used the wrong terms | the project's focus into the instance's `instructions.md` (search terms, spaces, pages) |
| `⚠ <instance>:` line: the `max_calls` limit reached | many given pages or many standards | raise `max_calls` (`./alespec plugin update <instance>`) |

<a id="confluence-source-pattern"></a>

#### Pattern: a Confluence source for spec and plan writing

A Confluence space (business requirements, design, test-writing and coding rules) can be bound to the source anchors with an instance of the factory `knowledge-base` — **no new plugin code and no task file are needed**. A known, fixed document (the project's LLD or HLD) is not a matter of search, though: the `design-input` instance of [`confluence-docbridge`](#confluence-docbridge) reads it word for word, without a model. The project adds the Atlassian MCP server in the platform settings (like any MCP server), and the developer signs in on it once with their own account; the framework does not install it and stores no secret for it. One instance reads two sources:

- the **company knowledge base**: it takes the space's address from the `conventions.md` line `**Company knowledge base:**` ([conventions.md](conventions.md)), and searches it, per anchor, for the rules that fit the phase (at `implement_sources` coding and comment rules, at `plan_code_sources` design rules, at `plan_test_sources` test-writing rules, at `spec_sources` and `cycle_open_sources` business rules and domain terms);
- the **pages given for the cycle**: it reads which pages to read from the *Given pages* table of the cycle's `cycle-sources.md` ([Cycle artifacts](cycle-artifacts.md)) — at `cycle_open_sources` the rows of phase `01`, at `spec_sources` all of them.

An instance used only as a source (the developer dropped `validate_scan`):

```json
{
  "plugin":   "knowledge-base",
  "enabled":  true,
  "run":      [ { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "implement_sources", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "atlassian",
    "tools": ["searchConfluence", "getConfluenceContent"],
    "max_calls": 10,
    "instructions": "instructions.md",
    "skip_in_ci": true
  }
}
```

One instance is enough: it branches on the `point.name` field of the input, so the same instance can be bound to every source anchor. One instance per anchor is needed only when an anchor needs a quite different focus (with its own `instructions.md`). The report (`kb-sources.md`: per page the title, the URL and what applies to the cycle) is the phase's source, and the document's Sources field names it. If the knowledge base or the given pages cannot be reached, the source anchor's usual question comes (retry · continue without the source · stop). Together with Jira and publishing, step by step: [Recipe: Atlassian setup](#atlassian-setup).

### `agent`

**What it is for.** The general subagent plugin. A **read-only** subagent does the instance's task (`instructions.md`) and writes the answer. It is for checks that need judgement: measuring the acceptance criteria on the change, whether a changelog entry exists, architecture rules. Installed by default, without an instance. **It runs only where a model runs** (`SKIPPED` in the CI).

**The subagent:** the framework installer puts three pre-installed plugin subagents on every platform — `as-plugin-agent-low`, `as-plugin-agent-medium`, `as-plugin-agent-high` —, which differ only in their model and effort (given by their own rows in `models.json`, per platform; [Model selection](model-selection.md)). The instance names only the level, never a model name — the config is shared between the platforms. **The subagent runs no command:** it reads files and writes only into the `out_dir`. Before the call the anchor runner writes the often needed inputs: `input/diff.patch` (the cycle's diff, `base_commit..head_commit`) and `input/changed-files.txt`. If another command's output is needed (coverage, a test log), a `command` instance with a smaller `priority` should produce it into its own `out_dir`, and `instructions.md` should refer to that.

**Anchor.** No default binding; typically `validate_scan` (problems go to the fix loop) or `after_validate`.

**`plugin_settings`:** `subagent` — **required, with no default**: `low` (fast and cheap, for checklist-like tasks), `medium` (for most review tasks, the recommendation), `high` (slow and costly: a large diff, subtle criteria); `instructions` (the task file's name, default `instructions.md`); `skip_in_ci` (default `false`): with `true` the runner writes `SKIPPED` in a CI run without a model call — recommended when the task can only be done in the developer's session (a personal MCP login, a question to the developer), or when a local run is enough ([The anchors in the central CI](#ci-after-merge)). `skip_in_ci` came with `agent` 1.1.0; an existing instance without it runs as before. No secret.

**If the task depends on an outside source** (a knowledge base, a wiki that may be down), `on_fatal: ask` on `validate_scan` is the recommendation: the source going down does not stop the validation, the phase asks (retry · continue without it · stop — [The anchor's consequence](#consequences)).

**Example — `07-acceptance-check`:** measuring the cycle's acceptance criteria on the change.

```json
{
  "plugin":   "agent",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": { "subagent": "high", "instructions": "instructions.md" }
}
```

```markdown
# 07-acceptance-check — agent task

## Task
Measure the cycle's acceptance criteria against the change. Read the spec
(`<cycle.dir>/spec.md`, its acceptance criteria section) and the prepared
`input/diff.patch` and `input/changed-files.txt`. For every criterion decide: met
(with evidence), not met, or not verifiable from the diff.

## Judging
- PASS when: every criterion is met or not verifiable from the diff (list those in the report).
- FAIL_FIXABLE when: a criterion is not met; one item per criterion, naming what is missing.
- FAIL_FATAL when: the spec or its acceptance criteria cannot be found.

## Stable item id
`ac-` + the criterion's number (e.g. `ac-3`).

## In CI
Run normally (the runner skips it where there is no model).

## Report
Write `acceptance-report.md` in the out_dir (criterion, verdict, evidence) and list it in `reports`.
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL` / the runner stops: `subagent` is missing or invalid | the required level is not given | `./alespec plugin update <instance>` — `low`, `medium` or `high` |
| `FAIL_FATAL`: a needed output is missing | the task would need a command's output, but the subagent runs no commands | a `command` instance with a smaller `priority` writes it, and `instructions.md` points to it |
| the subagent does not start on the platform | the three plugin subagents are not installed (an old installation) | reinstall the framework (`install.sh`) |
| `SKIPPED`: "no model in this context" | the anchor runs without a model (CI) | intended |

### `webhook`

**What it is for.** A short message to a **Slack** or **Microsoft Teams** incoming webhook — typically at the end of a 09 phase. A notifier never stops a phase: an unreachable webhook or a non-2xx answer is `SKIPPED`, with the reason. For e-mail a `command` instance is the right tool (for example `msmtp`).

**Anchor.** No default binding; one of the 09 `after` anchors per instance: `after_merge_deploy_test`, `after_create_pr`, `after_merge` (in the central CI the close of the PR round, [above](#ci-after-merge)).

**`plugin_settings`:** `format` (`slack` · `teams` — for Slack the *Incoming Webhook* URL of a Slack app, for Teams the URL of a *Workflows* flow "Post to a channel when a webhook request is received"; the plugin sends one Adaptive Card), `url_env` (the **name** of the variable holding the webhook URL), `text` and `title` (templates with placeholders: `{cycle}`, `{cycle_dir}`, `{point}`, `{phase}`, `{branch}`, `{outcome}`, `{where}` — `CI` or `local` —, `{run_url}`, `{instance}`), `skip_in_ci` / `only_in_ci`, `http_timeout`. `{outcome}` is made from the cycle's files: a newer `failed-validation-NN.md` → "stopped - human decision needed (…)", a report → "passed", otherwise "finished"; at the CI's `after_merge` "PR round closed (CI, no merge)" goes in front. The message sent is the `message.json` report.

**Secret:** the webhook URL — itself a credential. Locally in a file of `.alespec-secrets/` (`TEAM_SLACK_WEBHOOK_URL=https://…`), in the CI in the secret store under the same name.

**A ready instance:**

```json
{
  "plugin":   "webhook",
  "enabled":  true,
  "run":      [ { "point": "after_merge", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": {
    "format": "slack", "url_env": "TEAM_SLACK_WEBHOOK_URL",
    "text": "ale-spec {cycle}: {point} on {branch} - {outcome} {run_url}",
    "only_in_ci": true
  }
}
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `check` / the CI preflight is `FAIL_FATAL`: the variable is not set | there is no value under the `url_env` name | locally into `.alespec-secrets/`, in the CI into the secret store and the job's environment |
| `SKIPPED`: an HTTP error or a timeout | the webhook URL is outdated, or the network does not allow it | a new webhook URL; the target's reachability from the CI runner |
| the message does not appear on Teams | the URL belongs to an old *Incoming Webhook* connector, not to a *Workflows* flow | the URL of the Teams *Workflows* flow "Post to a channel when a webhook request is received" |

### `jira`

**What it is for.** One Jira operation per instance: **`read`** (the issue's fields into the `out_dir` — `issue.json` and a short `issue.md` —, so a later plugin or the agent can read them), **`comment`** (a comment from the `text` template), **`transition`** (a status change by the transition's name, for example "Done", or by a per-anchor map, below). Jira REST API v2. A `read` instance also answers the questions of `/as-brainstorm` (below). A failed call (no key, no `cycle-sources.md`, an unreachable server, an HTTP error, an unknown transition) is `SKIPPED`, with the reason — it stops no phase. Several operations = several instances (for example `02-jira-read`, `04-jira-comment`, `05-jira-move`).

**The setup's first question: source only, or the issues move too.** `./alespec plugin setup jira` asks first whether Jira is only the source of the cycles (one `read` instance) or whether the plugin should also move the issues with the cycle's phases (recommended when the team tracks its work on a Jira board): then a `transition` instance is made next to the reader, with the same server and secret names, and — recommended — one more for Done after the merge (`transition: Done` at `after_merge`, `skip_in_ci: true`; it cannot be a row of the `transition_map`, because `skip_in_ci` holds for a whole instance and the move instance also runs in the central CI). Without it nothing moves the issues to Done. A `comment` instance is optional.

**Which issues (`issues_from`).** `branch` (the default, the 1.0.0 behaviour): the issue key comes from the cycle's branch name (the `<jira>` placeholder of the branch template, [Concepts](concepts.md)); if the branch has none, from the cycle folder's name. `cycle-sources`: the issues in the *Jira issues* table of the cycle's `cycle-sources.md` ([Cycle artifacts](cycle-artifacts.md)); a missing file or an empty table is `SKIPPED`, with the reason. `comment` always works on the branch's issue.

**`read` on the cycle's issues** (`issues_from: cycle-sources`). With one row in the table the instance reads that issue and its neighbours: an epic's children (JQL `parent = <key>`; on Cloud `GET /rest/api/2/search/jql`, on datacenter `GET /rest/api/2/search`, there also with the `"Epic Link"` field when `parent` finds none), for another issue its linked issues. With several rows, exactly those issues. The output is `issues.json` and `issues.md`: per issue the key, the role (`main` · `given` · `child` · `linked`), the type, the title, the status and the fields; in `issues.md` the description is converted from Jira's wiki markup to markdown. `/as-add-cycles` completes the table of `cycle-sources.md` from `issues.json` (with the rows of the child and linked issues). A neighbour that cannot be read is a `warnings` line; if even the first issue cannot be read, `SKIPPED`.

**`read` on a question of the brainstorm** (`brainstorm_sources`, [The question anchor](#question-point)). The issue keys in the question are read the way the cycle's issues are (one key with its neighbours, several keys exactly those); a question without a key is a JQL search — `text ~ "<question>"`, within `project_key` when it is set, the newest first, or the question's own JQL after `jql:`, also within `project_key` when the JQL names no scope of its own (a project, an issue key, a parent) — that reads at most `search_limit` issues (default 10). The setup asks `project_key` once for the `read` and the `move` instance (a shared question), so the brainstorm searches the project's issues, not the whole site's. The output is the same `issues.json` and `issues.md`. Only a `read` instance answers: a `transition` or `comment` instance bound there is `SKIPPED`, so the brainstorm never moves an issue. The setup binds the `read` instance here (both the *source only* and the *source and moves* choice).

**The issues on the cycle's anchors (`transition_map`).** A `transition` instance can move the cycle's issues to a different status on each anchor: `transition_map` holds a transition or target status name per anchor, and `project_key` (the Jira project key, for example `AD`) is required with it. `./alespec plugin setup` asks the four rows one by one, each with the ideal status and a fallback for when the project has no such status; it never writes a row without asking:

| cycle stage | anchor | ideal | fallback |
|---|---|---|---|
| from pulling into the cycle to the end of the task list | `after_cycle_open` | `In Sdd Spec` | `In Progress` |
| implementation | `before_implement` | `In Sdd Impl` | `In Progress` |
| from validation to the PR | `before_validate` | `In Sdd Validate` | `In Progress` |
| after the PR | `after_create_pr` | `In Human Review` | `In Review`, or none (the row is left out) |

The instance is bound to the anchors of the rows. Without a PR (direct merge, `09`) the `after_create_pr` row is not bound; if the team asks, setup offers `before_merge_deploy_test` instead. **Every issue of the cycle moves.** With one row in the table the instance finds the issue's neighbours the way `read` does (an epic's children, another issue's linked issues), so they move even if the phase did not write them into `cycle-sources.md`; with several rows exactly those. An issue already in the target status is a success, without a call and without a warning. An issue whose workflow has no such transition now (for example an epic) is left out and named in a `warnings` line — `⚠ <instance>: <key> (<type>) not moved: …` —, which the phase's closing message shows too. If at least one issue moved or was already there, `PASS`; if none, `SKIPPED`. The report is `transitions.md`. The types in `skip_issue_types` (for example `["Epic"]`) are left out from the start, and the report names them. A run that ended with a stop (`--stopped`, for example `after_create_pr` when no PR was opened) makes no transition (`SKIPPED`). A missing `cycle-sources.md` or an empty table is `SKIPPED` too: `quick-flow` has no such file (its `before_validate` instance is `SKIPPED`), `small-change` runs none of the four anchors.

**In the CI.** On a CI runner (`CI=true` or `AS_CI_RUN=1`) there is no transition on `before_validate` (`SKIPPED`, "CI run - no transition on before_validate"): the PR round reruns the validation anchors, and an issue already in `In Human Review` must not move back. `after_create_pr` does move the issues when the CI opens the PR; `after_cycle_open` and `before_implement` do not run in the CI. **With central CI the Atlassian token must always be in the CI secret store:** the PR round's pre-check (`plugin-run.py --preflight`) runs the `check` of the `command` instances bound to the CI anchors — `before_validate` among them —, and the `check` fails on a missing secret. The remedy is the token in the store, not `skip_in_ci` (that would also turn off the `after_create_pr` transition in the CI).

**The `check`.** On a CI runner it only looks at the secrets and calls no Jira. Locally, a `transition` instance with `transition_map` reads the project's statuses (`GET /rest/api/2/project/<project_key>/statuses`): if a target status is missing for an issue type (one not in `skip_issue_types`), `FAIL_FATAL`, naming the type, the missing and the available statuses; on HTTP `401` / `403`, `FAIL_FATAL` with the token's next step. Then you change only the failing rows: `./alespec plugin update <instance>` (in a terminal the current status is the default; non-interactively `--set transition_map.<anchor>=<status>`; for an epic `skip_issue_types`), and the `check` runs again at the end. The other instances (`read`, `comment`) try the connection locally: `GET /rest/api/2/myself` (`401` / `403` / `404` → `FAIL_FATAL` with the token's next step), then, with a `project_key`, the project (`404` → `FAIL_FATAL`: no such project); the `PASS` names the account and the project. The order of the setup: the server, `project_key` and the secret names → the four statuses → the token and the e-mail address (the command asks them) → `check` → the failing rows asked again.

**Anchor.** No default binding. Recommended: `read` → `brainstorm_sources` and `before_validate`, with `issues_from: cycle-sources` `cycle_open_sources` (and `spec_sources`, if the stories' descriptions are the spec's source); `comment` → `after_create_pr` or `after_merge_deploy_test`; `transition` → `after_merge`, with `transition_map` the anchors of its rows. The usual pair when the project takes its work from Jira: a `read` and a `transition` instance with `transition_map`, both with `issues_from: cycle-sources` ([Recipe: Atlassian setup](#atlassian-setup)). **A merge-bound instance** (a `transition` to "Done" at `after_merge`) should have `skip_in_ci: true`: in the central CI `after_merge` is the close of the PR round, without a merge ([above](#ci-after-merge)).

**`plugin_settings`:** `operation` (`read` · `comment` · `transition`), `base_url` (for example `https://yourcompany.atlassian.net`; `./alespec plugin setup jira` cuts the root from the address of any Jira page — board, backlog, issue — and shows it; it proposes `project_key` from it too), `deployment` (`cloud` — e-mail and API token, Basic authentication; `datacenter` — a personal access token, Bearer), `user_env` (Cloud only: the name of the variable holding the e-mail address), `token_env` (the name of the token's variable), `issue_pattern` (the key's pattern, default `[A-Z][A-Z0-9]+-\d+`), `issues_from` (`branch` · `cycle-sources`, default `branch`), `text` (the comment template, with the `webhook` placeholders and `{issue}`), `transition` (the transition's name), `transition_map` (anchor → transition or target status name), `project_key` (the Jira project key; required with `transition_map`), `skip_issue_types` (the issue types left out of the transition), `fields` (the fields of `read`), `search_limit` (the most issues a brainstorm question reads with a search, 1–50, default 10), `skip_in_ci` / `only_in_ci`, `http_timeout`.

**Secret:** on Cloud an Atlassian Cloud API token (bound to an account) and the account's e-mail address, on datacenter the personal access token. Locally in `.alespec-secrets/local.env`, under the instance's variable names: `JIRA_COMMENT_TOKEN=…`, `JIRA_COMMENT_USER=name@example.com`; in the CI in the secret store under the same names. Only the variable name goes into the config; the token never reaches the output.

**A ready instance:**

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "after_create_pr", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "comment",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "JIRA_COMMENT_USER", "token_env": "JIRA_COMMENT_TOKEN",
    "text": "ale-spec {cycle}: {point} on {branch} - {outcome}"
  }
}
```

**An instance moving the cycle's issues:**

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "after_cycle_open" }, { "point": "before_implement" },
                { "point": "before_validate" }, { "point": "after_create_pr" } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "transition", "issues_from": "cycle-sources",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN",
    "project_key": "AD",
    "transition_map": { "after_cycle_open": "In Sdd Spec", "before_implement": "In Sdd Impl",
                        "before_validate": "In Sdd Validate", "after_create_pr": "In Human Review" },
    "skip_issue_types": [ "Epic" ]
  }
}
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `SKIPPED`: no issue key | the branch name holds no key (the cycle was opened without `--jira`), or the pattern differs | the `<jira>` placeholder of the branch template; or adjust `issue_pattern` |
| `SKIPPED`: no `cycle-sources.md`, or the *Jira issues* table is empty | the cycle was opened without a Jira input, or `quick-flow` ran | give the Jira key when opening the cycle; in `quick-flow` this is expected |
| `SKIPPED`: HTTP `401` / `403` | the token expired or lacks rights on the project; on Cloud the e-mail address is missing | a new token; the values of `user_env` and `token_env` |
| `SKIPPED`: unknown transition | the `transition` name does not match a transition or target status of the workflow | the exact name from the Jira UI |
| `⚠ <instance>: <key> (<type>) not moved: …` | the issue's workflow has no such transition now (for example for an epic) | add the transition to the workflow; or put the type into `skip_issue_types` |
| `check` is `FAIL_FATAL`: a status is missing for an issue type | a status of `transition_map` is not in the project's workflow; the message lists the missing and the available statuses | `./alespec plugin update <instance>`: only the failing rows again, with an available status; or put the type into `skip_issue_types` |
| the CI pre-check is `FAIL_FATAL` on the transition instance | the token is not in the CI secret store (the PR round checks the instance bound to `before_validate`) | the token and the e-mail address into the secret store, under the instance's names — not `skip_in_ci` |
| in the CI the issue of an unmerged PR moves to "Done" | the merge-bound `transition` instance runs in the CI too | `skip_in_ci: true` |
| `check` is `FAIL_FATAL`: a setting or a secret is missing | the instance is incomplete, or the secret is not in the named place | `./alespec plugin update <instance>`; the secret into `.alespec-secrets/` |

### `confluence-docbridge`

**What it is for.** The bridge between the repository and Confluence, in two roles. The two roles are one code, but **one instance per role** (`role`), with one shared Confluence account and token; each has its own address in `conventions.md`:

| role | what it does | its address in `conventions.md` | its anchors |
|---|---|---|---|
| `design-input` | reads the design documents (LLD, HLD) **live from Confluence** in every phase that plans from them; no copy enters the repository; answers the questions of `/as-brainstorm` with a Confluence search | the `**LLD …:**` and `**HLD …:**` lines (a page URL) | `brainstorm_sources`, `project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources` (20), `before_doc_sync` (50) |
| `doc-sync` | after the green gate of `/as-doc-sync` publishes the generated documents, one page each, into its own folders under the project's Confluence folder, updating each page in place | the `**Generated docs in Confluence:**` line (a folder or page URL) | `after_doc_sync` (50) |

The script calls Confluence, the model does not. The role knows its anchors: the interview writes them into `run`, and if the instance runs at another anchor all the same, the run is `FAIL_FATAL` (naming the role's anchors). Neither role runs on CI: on a CI runner (`CI=true` or `AS_CI_RUN=1`) the run is `SKIPPED` and the `check` is `PASS` without calling Confluence; no CI secret is needed. The review against the company standards and the model's reading of the knowledge base are not this plugin's work but [`knowledge-base`](#knowledge-base)'s: `confluence-docbridge` reads or writes known documents without a model; its one search is the CQL search of a brainstorm question.

#### The `design-input` role

**Where it reads from.** The LLD and HLD lines of the `## Project references` section of `conventions.md` (`references`: which of them, both by default): if the line's pointer is the URL of a Confluence page (`https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>/...`), it reads that; a repository path is read by the phase itself, as before. **More pages:** if the LLD (or the HLD) is split into several Confluence pages, list them right under the line, one URL per item, and leave the line itself empty — it reads every page, in this order:

```markdown
- **LLD (Low Level Design):**
  - https://yourcompany.atlassian.net/wiki/spaces/DT/pages/111/Overview
  - https://yourcompany.atlassian.net/wiki/spaces/DT/pages/222/Time-API
```

The entry gate of the cycles accepts the URL as a real LLD pointer too.

**How.** At each of its anchors it fetches the page fresh (`GET /wiki/api/v2/pages/<id>?body-format=storage`) and converts it to markdown with its own code: headings, paragraphs, lists (nested), tables, the code and noformat macros, block quotes, the note macros (info, note, warning, tip, panel, expand) as quotes, task lists, rules, bold, italic, code, links, page links (the page's title), dates. What it cannot convert (an image, a diagram, another macro) becomes a placeholder line with the page's link and a `⚠` line: the page is the source there. The text goes into the run's `pages/` folder (`pages/LLD.md`, `pages/HLD.md`; with more pages `pages/LLD-1.md`, `pages/LLD-2.md` …, in the trace `LLD 1`, `LLD 2`), which hides itself from git (`.gitignore` = `*`): **it is never committed**. The committed trace is `design-input.md`: per page the title, the URL, the version and the time it was read — it shows which version each phase worked from. If the page's version differs from the one an earlier anchor of the cycle read, a `⚠` line says so: the design changed during the cycle, and the documents of the earlier phases were written from the older version.

**Who reads it.** At the source anchors the report is a mandatory source of the phase, like every source anchor's: the second run of the project setup (`project_setup_sources`, when the plugins were set up first) proposes the stack, the architecture, the tests and the deploy from it, `01` plans the cycles from it (in mode A the anchor runs before the planning), `02` the requirements, `03a` / `03b` the plans. At `before_doc_sync` the design-drift comparison of `08` (`design-drift.md`) takes the design intent from it.

**A question of the brainstorm** (`brainstorm_sources`, [The question anchor](#question-point)). The pages the question names by URL are read; a question without a page URL is a CQL search on the site (`GET /wiki/rest/api/search`, `type = page AND text ~ "<question>"`, or the question's own CQL after `cql:`), which reads at most `search_limit` pages (default 5) — every space the account sees, not only the LLD's. The site is that of `base_url`, else of the question's page, of the LLD / HLD line or of the generated documents' folder. Each page goes into `pages/<NN>-<id>.md`, the list (title, URL, version, the search's excerpt) into `search.md`; the folder is the brainstorm's, git-ignored. An error there is only a warning: the brainstorm goes on without Confluence.

**Error handling.** At the source anchors an error (an unreachable server, an HTTP error, a missing token, a missing LLD line) is `FAIL_FATAL`: the phase asks — retry · continue without the source · stop. At `before_doc_sync` it is `SKIPPED` with a `⚠` line: the doc-sync does not wait for Confluence, and the drift comparison runs without the Confluence page then. If neither line is a Confluence page, the run is `SKIPPED` (the phase reads the file itself).

**The `check`.** It looks at the settings, the lines and the secrets, then reads the title and the version of each page: HTTP `401` / `403` → `FAIL_FATAL` with the token or access next step; `404` → `FAIL_FATAL`, the page URL is wrong. If no line holds a Confluence page, `FAIL_FATAL`: the role has nothing to read.

#### The `doc-sync` role

**What.** Two parts, each switched on its own: the **generated documents** — every top-level file of `docs-generated/` (`sync_docs`, default on) — and, optionally, the **test inventory** — per test category the summary `docs-generated/test-inventory/<category>/<category>-inventory.md` (`sync_test_inventory`, default off: the inventory normally goes to Testmo, [`testmo`](#testmo) `cases`). The single `TI-*.md` items are never published, and neither are the cycle's `specs/` documents. The repository stays the source; Confluence is a published copy. The script reads and uploads the files; the model never sees them.

**Where.** The `conventions.md` line `**Generated docs in Confluence:**` in the `## Project references` section (in a Hungarian project `**Generált dokumentumok a Confluence-ben:**`; without the line the instance's own value, [The plugins' own lines](#own-lines)) holds the URL of the **project's Confluence folder** (`https://<site>.atlassian.net/wiki/spaces/<KEY>/folder/<id>`) or parent page (`.../wiki/spaces/<KEY>/pages/<id>`). Under it the plugin keeps its own folders, the same in every cycle — never one per cycle: `<title_prefix> — docs-alespec-autogenerated` for the documents and `<title_prefix> — testinventory-alespec-autogenerated` for the inventory. It finds them among the folder's direct children and creates the missing one on its first run. The prefix is there because Confluence titles — folders too — are unique in a space, and a space usually holds several projects or modules. If the line is missing or says `none`, both the `check` and the run are `FAIL_FATAL`, the next step is `/as-project-setup references`.

**How.** Confluence Cloud REST v2. Each document has a stable title: `<title_prefix> — <path in docs-generated without .md>` (for example `adam-demo — architecture`; `title_prefix` defaults to the project folder's name). If the space already has a page with that title, the plugin updates it in place with a new version — Confluence keeps the history, the links stay —; if that page stands elsewhere in the space (for example under an earlier target), the plugin moves it into its folder with the same move call as dragging the page in the Confluence UI (`PUT /wiki/rest/api/content/<id>/move/append/<folder>` — a v2 update with `parentId` changes the parent but can leave the page out of the page tree, the folder listing and the sidebar), an unchanged page without a new version, and a `⚠` line names the moved pages; otherwise it creates the page there. Unchanged content makes no new version: a SHA-256 fingerprint of the content is kept in the page property `alespec-fingerprint`. The plugin converts the markdown to Confluence storage format itself: headings, lists, tables, code blocks (`mermaid` too, as a code macro), links. A link to another published document becomes a page link; a link to a repository file that is not published (for example a `TI-*.md`) stays plain text with the file's path. The report is `publish.md`: per part the folder (existing or created now), per document the title, the result (`created` · `updated` · `unchanged` · `updated (moved into the folder)` · `unchanged (moved into the folder)` · `failed`) and the page URL.

**Error handling.** An error at run time (an unreachable server, an HTTP error, a missing token, a folder of the same title elsewhere in the space) → `SKIPPED` and a `warnings` line, shown by the phase's closing message as a `⚠ <instance>: …` line: the doc-sync commit never waits for Confluence. To publish again: `plugin-run.py --point after_doc_sync --cycle-dir <cycle> --only <instance>`. If only one page fails, that page is a `warnings` line and the rest go on (`PASS`). A stopped run (`--stopped`) publishes nothing. Missing or invalid settings (both parts off, too), or a missing folder line → `FAIL_FATAL`.

**The `check`.** It looks at the settings, the folder line and the secrets, then reads the folder and says, per part, whether the plugin's folder exists or the first run creates it: HTTP `401` / `403` → `FAIL_FATAL` with the token or access next step; `404` → `FAIL_FATAL`, the folder URL is wrong.

#### Common

**The setup interview** (`./alespec plugin setup confluence-docbridge`): (1) what it is for — the cycle's design input, doc sync, or both (recommended when the LLD is a Confluence page): for both, two instances are made one after the other, named by role (`<NN>-docbridge-design-input`, `<NN>-docbridge-doc-sync`); (2) the role's anchors, shown; (3) the addresses into the `conventions.md` lines: the URL of the LLD (and HLD) page, and the project's Confluence folder; (4) the server and the secret names — the same for the two instances; (5) `doc-sync` only: the parts and `title_prefix` (the project's name proposed); finally the `check` of each instance.

**`plugin_settings`:** `role` (`design-input` or `doc-sync`, required), `base_url` (empty: taken from the address URL, for example `https://yourcompany.atlassian.net`), `deployment` (`cloud`; Confluence Data Center has no REST v2, not supported), `user_env` (the name of the variable holding the account e-mail), `token_env` (the name of the token variable), `references` (`design-input`: `["LLD", "HLD"]`), `search_limit` (`design-input`: the most pages a brainstorm question reads, 1–20, `5`), `title_prefix` (`doc-sync`: the prefix of the folder and page titles; empty: the project folder's name), `sync_docs` (`doc-sync`: `true`), `sync_test_inventory` (`doc-sync`: `false`), `http_timeout` (`30`).

**Secret:** an Atlassian Cloud API token (bound to the account; the same token works for Jira and Confluence) and the account's e-mail address, **under the same names in the two instances**. A script cannot use the Atlassian MCP login of the agent session, hence the token. Locally in `.alespec-secrets/local.env`, one line each: `ATLASSIAN_USER=name@example.com`, `ATLASSIAN_TOKEN=…`. If the project already has a `jira` instance with the same account, the setup recommends its identifier, so the names are shared. The account needs read access to the design pages, and write access to the space of the doc-sync folder (it creates folders and pages).

**Installing:** not part of the base install: `./install-plugin.sh confluence-docbridge --path <project>`, then in the project `./alespec plugin setup confluence-docbridge`. The whole Atlassian setup: [Recipe: Atlassian setup](#atlassian-setup).

**Two ready instances** (with shared secret names):

```json
{
  "plugin":   "confluence-docbridge",
  "enabled":  true,
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "project_setup_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "before_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "role": "design-input", "references": ["LLD", "HLD"],
    "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN"
  }
}
```

```json
{
  "plugin":   "confluence-docbridge",
  "enabled":  true,
  "run":      [ { "point": "after_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "role": "doc-sync",
    "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN",
    "title_prefix": "adam-demo",
    "sync_docs": true, "sync_test_inventory": false
  }
}
```

**Typical errors:**

| symptom | cause | what to do |
|---|---|---|
| `FAIL_FATAL`: `role must be design-input … or doc-sync` | `role` is missing or misspelt | `./alespec plugin update <instance>`: the role |
| `FAIL_FATAL`: `the design-input role runs at …, not at after_doc_sync` | the instance is bound to the other role's anchor | `run` with the role's anchors; a separate instance for the other job |
| `design-input` `FAIL_FATAL`: no Confluence page in the LLD line | the LLD line is a repository path, or missing | `./alespec plugin update <the design-input instance> --set conventions:lld=<URL>`: the URL of the LLD page (it writes the line too) |
| `⚠ … changed during the cycle` | the LLD page got a new version during the cycle | bring the documents of the earlier phases in line with the new version if the change touches them |
| `⚠ … not converted` | an image, a diagram or another macro stands on the page | that part is read on the page; the phase follows the placeholder's link |
| `FAIL_FATAL`: no Confluence folder in `conventions.md` | the `**Generated docs in Confluence:**` line is missing or says `none` | `./alespec plugin update <the doc-sync instance> --set conventions:publish=<URL>`: the URL of the project's folder or parent page (it writes the line too) |
| `FAIL_FATAL`: the root is not a folder or page URL | the line's URL is not of the form `.../spaces/<KEY>/folder/<id>` or `.../spaces/<KEY>/pages/<id>` | the folder's or page's URL from the browser, exactly |
| `FAIL_FATAL`: `sync_docs and sync_test_inventory are both false` | both parts are switched off in the `doc-sync` instance | `./alespec plugin update <instance>`: switch one on |
| the `check` `FAIL_FATAL`: HTTP `401` / `403` | the token or the e-mail is wrong, or the account has no access to the space | a new token; the values of `user_env` and `token_env`; access to the space |

### `testmo`

**What it is for.** The project's test results should not stay only in the cycle's `test-report/` folder but also be in the team's Testmo instance, traceable run by run. One mode per instance (`mode`):

- **`results`** (`after_validate`) — the result files of the `junit`-format categories of the validation rounds' `results.json` into Testmo **automation runs**: **one run per round and test category, with its own source** (`unit`, `integration` …, with `source_prefix` before it, if set — Testmo groups the runs and their trends by source); the run and its thread carry their duration; **every round of the validation is uploaded** — the earlier rounds before the last one (with the outcome `superseded by round-NN`), so a failed round and the round after the fix are both visible (`rounds: last` only the last one). The run name is the **full cycle folder name** and the round (`cycle-05-tariffs · round-01`, `cycle-06_quick-flow_fix-rounding · round-01`, `cycle-06.1_bugfix_quick-flow_x · round-01` — so the run of a quick-flow or a bugfix cycle never gets its parent cycle's name), in the PR round `· pr`, on the stop path `· STOPPED`; the tags `alespec`, the full cycle folder name, the branch and `extra_tags`; the fields the cycle, the round, the commit, the branch, `dirty` and the outcome; the links the PR and the CI run, when known. After the upload it links the tests of the last round **to the `TI-…` cases of the test inventory**: the test names of the item's steps (the `Checked by` lines) give the tests exactly; without them the selector of the item's run command (`::test_up`, `-Dtest=Class#method`, a whole class `-Dtest=QuoteServiceTest`, `-k`, `-t`) gives the test's name, its file the class (a nested class, `Outer$Inner`, belongs to the outer class's file) — so the results of a test collect in one case across cycles. An item whose file ran but whose names match none of its tests is a warning in the report, never silently skipped. It saves the run ids for the doc-sync too (`testmo-runs.json`). **In a quick-flow cycle** (the bugfix quick-flow too) nothing goes into the inventory, so every uploaded test that no `TI-…` case links gets **its own case** in the `cycles / <cycle folder> / automated` folder (name: `<class or file>.<test>`, tags `alespec`, `alespec-automated`, the cycle), and the case refers to the test's results (automation link); a next round finds the same case (by the link or the name), no second case is made.

**The layout of the Testmo repository** (the `cases` mode):

```text
Test-inventory/            ← the project's test inventory: the tests that live across cycles
  unit/  integration/  manual/  …     (one folder per category, with `TI-<PREFIX>-NNNN` cases)
cycles/
  cycle-01-<name>/
    manual/                ← the `TG-NN` groups of the cycle's manual test plan
  cycle-06_quick-flow_<name>/
    automated/             ← in a quick-flow cycle: the cycle's tests outside the inventory (made by the `results` mode)
```

The `TS-NN` / `TC-NN` scenarios of the plan are **not** Testmo cases: they are the design of tests that do not exist yet. A test becomes an inventory case when the doc-sync takes it into the inventory; a quick-flow cycle's own test never goes into the inventory, its case lives in the `automated` folder — with its content from the cycle's `spec-plan.md`: in the description the cycle's goal, the test's line of the testing strategy (found by the test's method or class name), the test and the cycle; one step with the run command and the expected result; a `dod-nn` tag per DoD the line names (an existing case is updated when it differs).

- **`cases`** at **`after_doc_sync`** — the project's test inventory (`docs-generated/test-inventory/`, the input's `cycle.inventory`) into the `Test-inventory` folder (`inventory_folder`; an existing folder of that name is reused), **one subfolder per category**: **one** case per `TI-…` (`TI-… — <title>`), found by its `ti-…` tag, so a reused test is never a second case; the item's steps one by one, each with its own expected result and the names of the tests that check it (an item in the old single-field form: the whole expected result on the last step), the description with the goal, the category, the environment, the run command, the recipe, the last run and the source cycle; tags `alespec`, `alespec-inventory`, `ti-…`, the category and the source cycle. The case of an item retired in the inventory, or no longer in it, gets `alespec-retired` (never deleted). At the same time it links the results of the cycle's **last validation round** to the `TI-…` cases (a new test got its case just now), and the `TG-NN` case of a group taken into the inventory as a recurring manual test (`TI-M-…`, by its `Source group` field) gets `alespec-promoted` and the `ti-…` tag — the test lives as one case. If a `TI-…` has two cases made by hand, the plugin updates the first and warns.
- **`cases`** at **`after_manual_test_plan`** — the `TG-NN` groups of `manual-test-plan.md` (`/as-manual-test-plan`; the input's `cycle.manual`) as **manual test cases** into `cycles / <cycle folder> / manual`: the one-off manual checks of the cycle a tester runs in Testmo. The name `TG-NN — <name>`; one step per row of the group's step table (the step and the `curl` / URL call → step, the expected result → expected); in the description what is tested, the prerequisite, the start commands of the environment rows the group names (all of them, when it names none), the `.http` blocks whose request no step's call already holds, the cleanup, the automatically covered tests and the covered `DoD-NN` / `TS-NN` / `TI-…`; tags: `alespec`, `alespec-manual`, `cycle-NN`, `tg-nn`, `dod-nn`, `from-ts-nn`, `ti-…`. The case is meant to be run on its own, without the plan document. Every run of `/as-manual-test-plan` syncs again (by `TG-NN`: update, `alespec-retired`, never delete). In both `cases` anchors a case whose content has not changed is left alone (`unchanged`; compared with the HTML entities resolved, as Testmo stores them), so a repeated sync adds no new case version in Testmo.

The two modes together give the whole picture, so a team that uses Testmo needs **two instances**, with the same instance, project and token.

**A Testmo project shared by several apps.** In Testmo the repository folders and the automation sources are project-wide, and a source cannot be put in a folder. So the setup asks whether another app uses the same Testmo project: if so, both instances get the project's name as `folder_root` (the repository: `adam-demo / Test-inventory / <category>`, `adam-demo / cycles / <cycle folder> / manual`) and as `source_prefix` (the sources: `adam-demo-unit`, `adam-demo-integration`) — without it two apps' `unit` runs fall into one source and their trends mix; if the project belongs to the app alone, both stay empty.

**Two upload paths** (`uploader`, `results` only): **`rest`** (default) — the plugin converts the JUnit into Testmo test items itself (by the official CLI's rules: the key is the sha256 of `<classname>.<name>`, the time in microseconds, the failure text in a highlighted field), and calls the REST API, at most 250 tests per batch; **`cli`** — the official Testmo CLI (`@testmo/testmo-cli`, `cli_version`) in a container (`runtime: auto` = podman, then docker; `local` = the machine's `npx`), the project mounted read-only, the token only through `-e TESTMO_TOKEN`; the CLI's output into `testmo-cli.log` of the `out_dir`. Both paths give the same run shape. The `cases` mode and the linking are always REST.

**Turning the linking on.** **Automation linking** must be on in the Testmo project's settings; without it the upload happens and the linking is skipped with a warning.

**Anchor.** No default binding; the first question of `./alespec plugin setup testmo` decides it: `results` → `after_validate` (50), `cases` → `after_manual_test_plan` (50) and `after_doc_sync` (50).

**`plugin_settings`:** `mode` (`results` · `cases`), `instance` (the instance's address, for example `https://yourcompany.testmo.net`; `./alespec plugin setup testmo` takes the root from the address of any Testmo page, and proposes `project_id` from it), `project_id` (the project's number), `token_env` (the name of the token variable), `uploader` (`rest` · `cli`), `cli_version` (`1.5.0`), `runtime` (`auto` · `podman` · `docker` · `local`), `image` (`docker.io/library/node:22-alpine`), `source_prefix`, `rounds` (`all` · `last`), `run_name` (`{cycle} · {round}{suffix}`, `{cycle}` is the full cycle folder name; more placeholders: `{cycle_dir}` — the same —, `{branch}`), `milestone` (the name of an existing milestone; a missing one is a warning), `extra_tags`, `folder_root`, `inventory_folder` (`Test-inventory`), `template` (`Case (steps)`), `only_in_ci` / `skip_in_ci`, `fail_on_upload_error` (`false`), `http_timeout` (`30`).

**Error handling.** A settings error (a missing `instance`, `project_id`, token, an unknown `mode`, a `template` that does not exist) → `FAIL_FATAL` with the fix. A Testmo error during the run (`401`, `403`, an unreachable instance, `5xx`) → `PASS` with a warning (in the message and in `testmo-report.md`); with `fail_on_upload_error: true`, `FAIL_FATAL`. A missing JUnit file → a warning, the rest is uploaded; none at all → `SKIPPED`.

**Secret:** the Testmo API token (Testmo: your profile, API access), in `.alespec-secrets/`: `QA_TESTMO_TOKEN=…`; the second instance uses the same name. In CI in the secret store under the same name, with `TESTMO_TOKEN` as a fallback. The token goes only into the `Authorization: Bearer` header; never on a command line, in a log or in a report.

**Two ready instances:**

```json
{
  "plugin":   "testmo",
  "enabled":  true,
  "run":      [ { "point": "after_manual_test_plan", "priority": 50 },
                { "point": "after_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "mode": "cases",
    "instance": "https://yourcompany.testmo.net", "project_id": "1",
    "token_env": "QA_TESTMO_TOKEN"
  }
}
```

```json
{
  "plugin":   "testmo",
  "enabled":  true,
  "run":      [ { "point": "after_validate", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "mode": "results",
    "instance": "https://yourcompany.testmo.net", "project_id": "1",
    "token_env": "QA_TESTMO_TOKEN", "uploader": "rest"
  }
}
```

**Typical errors:**

| symptom | cause | fix |
|---|---|---|
| `PASS` with a warning: HTTP `401` / `403` | the token expired, or it has no access to the project | a new token in the Testmo profile; the value of `token_env` |
| warning: "automation linking is disabled" | linking is off in the Testmo project | turn on "Automation linking" in the project's settings |
| warning: no test inventory folder in Testmo yet | the `cases` instance has not run at `after_doc_sync` yet (or its `folder_root` differs) — before the first doc-sync this is normal | the `cases` instance at `after_doc_sync`, with the same `folder_root` |
| warning: a `TI-<PREFIX>-NNNN` has more than one case in the inventory folder | someone also created it by hand | delete the extra case in Testmo (the plugin updates the first) |
| `FAIL_FATAL`: the template does not exist | the `template` name matches none of the project's case templates | the template name from the Testmo project's settings |
| `SKIPPED`: no JUnit file | the run table's `Format` cell is not `junit`, or the report was not produced | the project's run table (`/as-project-setup`), test reporting with JUnit |
| `FAIL_FATAL`: no runtime for the CLI | `uploader: cli`, but no podman / docker (or `npx` for `local`) | install a runtime, or `uploader: rest` |

<a id="atlassian-setup"></a>

## Recipe: Atlassian setup

This recipe connects the project to the company's Atlassian environment step by step: the cycle takes its work from Jira, reads the company knowledge base and the project's documents from Confluence, moves the issues along the cycle's anchors, and publishes the generated documents to Confluence. Three plugins share the job: **searching** the knowledge base goes through the factory [`knowledge-base`](#knowledge-base) plugin (a plugin of the `mcp` type: the Atlassian MCP server, with the developer's own sign-in, no token), **Jira** through the [`jira`](#jira) plugin, **reading the LLD live** and **publishing** through the two instances of [`confluence-docbridge`](#confluence-docbridge) (`design-input`, `doc-sync`; `jira` and `confluence-docbridge` are REST, with one shared Atlassian API token).

**In an empty project** this recipe comes before the project setup: you answer yes to the very first question of `/as-project-setup` ("Do you want to set up document-management plugins first?"), steps 2–7 go in the first run of the plugins (the instances with `./alespec plugin setup <code>`), and the second run of the setup already proposes from the LLD ([above](#empty-project)).

**1. The code.** None of the three plugins is part of the base install; their code has to be installed from the framework repository:

```bash
./install-plugin.sh jira confluence-docbridge knowledge-base --path <project>
```

**2. The lines of `conventions.md`.** `/as-project-setup references` — the references interview always asks where the LLD is: if the LLD is a Confluence page, the `**LLD (Low Level Design):**` line holds the page's URL (for example `https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>/LLD`), and the `design-input` instance reads it from there — the HLD line the same way. Next to it, it asks two Confluence lines: `**Company knowledge base:**` (the URL of the knowledge base — a Confluence space or page, a wiki, a SharePoint site —, with one sentence on what it is for: coding, comment and API standards, design rules) and `**Generated docs in Confluence:**` (the URL of the project's Confluence folder or parent page — the `doc-sync` instance of `confluence-docbridge` keeps its own folders under it —, for example `https://<site>.atlassian.net/wiki/spaces/<KEY>/folder/<id>`). Either may say `none — <reason>`; then `knowledge-base` reads only the pages given for the cycle (the review needs `standard_pages`), and the `doc-sync` instance is `FAIL_FATAL`. When these plugins are set up, the addresses are their answers (`to-conventions.json`, [The plugins' own lines](#own-lines)): the interview recommends them, and a different answer goes into the instance too; if the space or the folder moves, `./alespec plugin update <instance> --set conventions:<kind>=<URL>` rewrites the instance and the line at once ([conventions.md](conventions.md)).

**3. The Atlassian MCP server (for reading Confluence).** On Claude Code, add the Atlassian MCP server (a remote `http` server, address `https://mcp.atlassian.com/v2/mcp`; the old `/v1/` address is being retired) to `.mcp.json` in the project root as the server's own documentation describes (on the other platforms to their own MCP settings: [Agent-specific integration](platform-integration.md#mcp-servers)), then restart the session — a running session does not see the new server. On the first call you sign in on it once with your own Atlassian account (OAuth): on the consent page choose the company's site; reading needs only the Read and Search permissions. No token is needed: nothing goes into `.alespec-secrets/` or the config. The server's name in `.mcp.json` (for example `atlassian`) becomes the `server` setting of the `knowledge-base` instance. The sign-in is personal and CI does not have it — that is why `knowledge-base` defaults to `skip_in_ci: true`.

**4. The Atlassian API token (for the two REST plugins).** `jira` and `confluence-docbridge` call with an Atlassian Cloud API token and the account's e-mail address (the token is bound to the account and works for both products). When the instances of steps 5 and 7 are set up, `./alespec plugin setup` asks the identifier of the variable names: at the first instance answer `ATLASSIAN` (the recommendation) → `ATLASSIAN_USER` / `ATLASSIAN_TOKEN`; at the others it recommends the same identifier, so every `jira` and `confluence-docbridge` instance uses this one pair. The first instance's `check` writes them as empty lines into `.alespec-secrets/local.env`, and you type the values in an editor once. Only the names go into the config, never the value. With central CI the token and the e-mail address of the `jira` instances also go into the CI's secret store under the same names ([Secrets](#secrets)) — `confluence-docbridge` never runs on CI —; those of the `jira` transition instance always, because the PR round's preflight looks for them because of `before_validate`.

**5. `jira`: a read instance and a transition instance** (`./alespec plugin setup jira`). The interview's first question: is Jira only the source of the cycles, or should the plugin move the issues too — on the second answer (recommended with a Jira board) it makes both instances below, and the Done instance after the merge (`transition: Done`, `after_merge`, `skip_in_ci: true`); on the first only the reader.

- **The reader** (`operation: read`, `issues_from: cycle-sources`) bound to `brainstorm_sources`, `cycle_open_sources` and `spec_sources`: it answers the questions of `/as-brainstorm` with the issues they name or a JQL search; when the cycle opens with one key it also reads an epic's children or the linked issues (`issues.json`, `issues.md`), and when the spec is written the stories' descriptions are the spec's source.
- **The transition instance** (`operation: transition`, `issues_from: cycle-sources`, `project_key`, `transition_map`): the setup asks the status of the four cycle stages one by one, with the ideal one and a fallback — `after_cycle_open` → `In Sdd Spec` (fallback `In Progress`), `before_implement` → `In Sdd Impl` (`In Progress`), `before_validate` → `In Sdd Validate` (`In Progress`), `after_create_pr` → `In Human Review` (`In Review`, or none). Once the token is typed in, the `check` reads the project's statuses per issue type; if one is missing, it names the missing and the available ones, and `./alespec plugin update <instance>` changes the failing rows (for an epic `skip_issue_types`). The ready config: [`jira` — the instance that moves the cycle's issues](#jira).

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 10 },
                { "point": "spec_sources", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "read", "issues_from": "cycle-sources",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN"
  }
}
```

**6. `knowledge-base`: the knowledge base, the given pages and the review** (`./alespec plugin setup knowledge-base`; the tool names from the server's tool list). One instance is enough: its default binding is the question anchor of the brainstorm, the five source anchors and `validate_scan`; `./alespec plugin setup` recommends it, and the developer may drop the anchors the knowledge base has nothing for.

- **On the source anchors** (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) it takes the address from the `**Company knowledge base:**` line and searches, per anchor, the rules that fit the phase; at `cycle_open_sources` and `spec_sources` it also reads the pages given for the cycle (the *Given pages* table of `cycle-sources.md`). The report is `kb-sources.md`.
- **On `brainstorm_sources`** it answers the questions of `/as-brainstorm` from the knowledge base (`kb-answer.md`).
- **On `validate_scan`** it measures the cycle's change against the standards (the pages of `standard_pages`, or searched in the knowledge base); a deviation is a fixable item for the fix loop. The framework field `on_fatal: ask` fits the review: if Confluence cannot be reached, the validation does not stop but asks.

The settings: `server: atlassian`, `tools` the server's search and page-fetch tools (on the Atlassian server `searchConfluence` and `getConfluenceContent`), `max_calls: 10`, `skip_in_ci: true`, and, if the developer knows them, the pages of the standards (`standard_pages`). No task file is needed; `instructions.md` only for the project's own focus. The ready config: [`knowledge-base`](#knowledge-base).

**7. `confluence-docbridge`: the `design-input` and the `doc-sync` instance** (`./alespec plugin setup confluence-docbridge`). The interview's first question is what it is for: the cycle's design input, doc sync, or both — when the LLD is a Confluence page it recommends both, and the two instances are made one after the other, with shared secret names.

- **`design-input`**, bound to the question anchor of the brainstorm (`brainstorm_sources`: a Confluence search for the question), the planning source anchors (`project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`) and `before_doc_sync`, reads the page of the LLD (and HLD) line fresh at every anchor; its text goes into the run's git-hidden `pages/` folder, the committed trace is the page's version. The `check` reads each page's title and version.
- **`doc-sync`** at `after_doc_sync` (50): the interview asks what to synchronise (the generated documents — recommended — and/or the test inventory), the project's Confluence folder (into the `conventions.md` line) and `title_prefix` (the project's name proposed); under the folder the plugin keeps `<prefix> — docs-alespec-autogenerated` (and `<prefix> — testinventory-alespec-autogenerated`), the same in every cycle. The `check` reads the folder (`401` / `403`: the token or the access; `404`: a wrong URL) and says which of its folders the first run creates.

The ready configs: [`confluence-docbridge`](#confluence-docbridge).

**8. A cycle after the setup.**

- **`/as-brainstorm` (any time):** a question that needs knowledge outside the repository goes to all three at once (`brainstorm_sources`): `confluence-docbridge` searches Confluence, the `jira` reader reads the issues the question names or searches with JQL, `knowledge-base` answers from the knowledge base; the brainstorm writes the findings into its working file with their source.
- **`/as-add-cycles` (01):** when the cycle opens, the phase asks for the Jira input (one key — for example an epic's —, a list of keys, or `none`; it proposes a key found in the task's text) and the given pages (Confluence, wiki, SharePoint, …), and writes `cycle-sources.md`. At `cycle_open_sources` the `jira` reader walks the epic's children, `design-input` reads the LLD page live (the basis of planning the cycles), `knowledge-base` reads the knowledge base and the given pages; what they find goes into the *Sources* line of the roadmap block. `after_cycle_open` moves the issues to `In Sdd Spec`.
- **`/as-write-spec` (02) and the plans:** more pages can be given (the phase appends them to `cycle-sources.md`); the reports of `spec_sources` (the stories' descriptions, the knowledge base's business rules, the given pages) are the spec's sources, and the spec's Sources subsection names them. Plan writing (`plan_code_sources`, `plan_test_sources`) and implementation (`implement_sources`) get the knowledge base's rules the same way; the spec and the plans get the LLD from a fresh read of `design-input`, and if the page got a new version during the cycle, a `⚠` line says so.
- **The issues move with the anchors:** `before_implement` → `In Sdd Impl`, `before_validate` → `In Sdd Validate`, `after_create_pr` → `In Human Review`. An issue left out (for example an epic) is a `⚠` line in the phase's closing message.
- **`/as-validate` (07):** the review of `knowledge-base` against the standards on `validate_scan`; the fix loop fixes the deviations.
- **`/as-doc-sync` (08):** at `before_doc_sync`, `design-input` reads the LLD again for the drift comparison; after the green gate, at `after_doc_sync`, the `doc-sync` instance publishes the main documents of `docs-generated/` (and, when switched on, the inventory summaries) into its folders, updating the existing pages in place. If Confluence cannot be reached, a `⚠` line says so, and `--only` publishes again.

If a source drops out or the MCP sign-in has expired, the phase asks: [Troubleshooting](troubleshooting.md).

## See also

- [Quality gates, decision log and review](quality-gates.md) — the `validate_scan` anchor in the validation and the DoD;
- [Self-healing loops](self-healing-loops.md) — how a plugin item becomes fix work;
- [Cycle artifacts](cycle-artifacts.md) — the anchor folders in the cycle's `test-report/` folder;
- [Centralized CI](centralized-ci.md) — the preflight, `after_merge` and Sonar in the CI;
- [Installation](installation.md) — the framework installer, the plugins installed by default and the plugin subagents;
- [Troubleshooting](troubleshooting.md) — if a plugin's loading, self-test or answer stops.
