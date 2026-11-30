---
phase: 00
name: as-project-setup
description: "(descriptions.json)"
prerequisites: []
output:
  - "conventions.md (project root)"
prev: null
next: as-add-cycles
subagents:
  - "agents/as-researcher.md"
shared:
  - "shared/git-preflight.md"
  - "shared/subagent-missing.md"
---
# 00 — Project setup
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

---

This prompt runs first at the start of a new project, and **can be re-run at any time** — for example to set up the plugin instances or the deploy later (see "Re-running"). Its purpose is to record the project's conventions, which all further development cycles (02–09) will reference.

---

## Git preparation — the setup never runs on the main branch (BD12)

The `00-project-setup` **itself works on a branch** too: on the branch of a running cycle, or on its own `feature/project-setup` branch. The change of the setup is also the project's history — in a PR project it gets to the main branch with a PR, the same way as a cycle. **Chicken-and-egg order:** detect the *availability* of git right here, at the start; the formal recording of "is there (and will there be) version control" (BD11) happens further below, in the questions.

1. **Detecting git availability:** `git rev-parse --is-inside-work-tree` (or `git rev-parse --git-dir`).
   - **If there is no git / not a git repo** → **do not** create a branch, **do not** PR/merge. Continue directly with recording the conventions; the VCS question below (BD11) records the "NO VCS" flag into `conventions.md`.
   - **If git exists** → the branch is the script's decision; first without side effects:
     ```bash
     python3 <platform-scripts-mappa>/setup-branch.py --dry-run
     ```
     The `SETUP-BRANCH:` line of the output says the mode:
     - **`(cycle)`** — the working tree is on the branch of a running cycle: the setup goes **here**, without a question — it becomes part of the cycle, and gets to the main branch with the cycle's PR (or merge). You open no branch; the commit is on the cycle branch per the `conventions-change` rule.
     - **`(continued)`** — you are on an earlier setup branch that is not merged yet: you continue there.
     - **`(new)`** — you are on the main branch: **a new branch is needed even if there are cycles already**. Run the branch-opening preflight (below), then the script without `--dry-run` — it creates the branch and switches to it (`feature/project-setup`, with a taken name `feature/project-setup-2`, `-3` …):

<!-- INCLUDE:shared/git-preflight.md -->

     ```bash
     python3 <platform-scripts-mappa>/setup-branch.py
     ```
     - **`exit 1`** (you are on another branch or on a detached HEAD) → **STOP**: the output gives the switch command.
2. **Back-integration at the end of the run:** see "Closing" — on a cycle branch there is none (the cycle carries it); on the setup branch, in a PR project (`PR submission: yes`), `/as-create-pr` opens a PR, without PRs a direct merge into `main` according to `## <sec:cv_merge_strategy>` (BD7/BD15, BQ7).

---

## Your task

Create a `conventions.md` file in the project root according to the structure below, together with the user. The technologies (e.g. Playwright, pytest) and settings appearing in the structure are **recommended defaults**; these must be customized based on the project's actual tech stack (e.g. Node/Jest, Go/go test, etc.).

**How the setup goes — a few questions and a table of proposed values, with one approval.** The user does not start with a long interview: you propose most of the decisions, and they approve them at once.

1. **Proposals from the repo — before you ask.** Look through the build, CI and package-manager files (`package.json`, `pom.xml`, `build.gradle*`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `*.csproj`, `Dockerfile*`, `docker-compose*`, `.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml`, `sonar-project.properties`), the `.gitignore`, the existing tests and the deployment set (`deploy/`, `k8s/`, `helm/`, `charts/`, `manifests/`). The proposal of every question and every table row comes from these. Call `as-researcher` only in the Mode B case below.
2. **The core — a few serious questions, with a recommendation** (below: *The core*). These need an answer, `undecided` cannot be said here.
3. **The other fields in a table of proposed values, for one itemised approval** (below: *The table of proposed values*). For any row the user can say: `undecided` — not decided yet.
4. **The probes after the approval**, only for the filled-in rows (below: *Probes after the approval*).

<!-- INCLUDE:shared/questions.md#questions-form -->

<!-- INCLUDE:shared/questions.md#questions-round -->

### The core — questions with a recommendation

At most **5 questions**, in the question form and the questioning round above (at most 5 in one round; what does not fit goes into the next round). One question covers one topic, your recommendation comes from the repo:

1. **git** — the version control, the main branch, the branch-name template, the commit format and the merge strategy (with the access probe);
2. **tech stack** — the language, the runtime, the framework, the structure, the ports;
3. **test stack**;
4. **test execution** (KT1);
5. **quick static checks** — the `implement` rows run at the end of `06`, together with the binding check of the configuration. The validation's checks (code analysis, security scanner, a lint in the validation) are not questions here: they are plugin instances at the `validate_scan` anchor (`.alespec-plugins/`, the plugin step).

The details of the topics:

- **Presence of version control (BD11 — GATE, first):** <!-- INCLUDE:lang/00-project-setup.md#BD11-vcs-kerdes --> You already detected the *availability* of git in the "Git preparation" step; here you record the intent. If there **is none and will be none**, write into the `## <sec:cv_git_conventions>` section **explicitly**: <!-- INCLUDE:lang/00-project-setup.md#BD11-nincs-vcs-flag --> This flag **gates** all git steps of 01 (and the other phases): in that case there is no `git switch -c`, no branch warning, no commit there — only the `specs/cycle-NN-<name>/` folder + roadmap is created.
- **Branch naming (BD8 — part of the git question, only if there is VCS):** the rule is a **template**, with placeholders: `cycle-NN` (the identifier of the cycle — the framework fills it in when the cycle is opened), `<name>` (the name of the cycle), `<jira>` (the ticket number, if the organisation asks for it). **Recommendation:** `feature/cycle-NN-<name>`; in an organisation with Jira tickets for example `feature/<jira>-cycle-NN-<name>`. If the user points to a document, read it (a large document with `as-researcher`), and propose a template from it. Write the template into the **<field:f_branch_naming>** field of `## <sec:cv_git_conventions>`, in backticks. If the template contains `<jira>`, the framework asks for the ticket number when the cycle is opened. The **folder name** is independently always without a prefix, plainly `cycle-NN-<name>` (BD3).
- **Merge strategy + back-integration (BD7/BD15, part of the git question):** **the provider comes from the installation** (like `SDD mode`): `python3 <platform-scripts-mappa>/alespec-version.py --json` — if the output has `git_provider`, you **do not ask** about the provider: you map it to the bound value of the `<field:f_provider>` field (`github` → `GitHub`, `gitlab` → `GitLab`, `bitbucket-cloud` → `Bitbucket Cloud`, `bitbucket-server` → `Bitbucket Server`, `local` → the "no PR" value in the language of the project: `Lokális (nincs PR)` / `Local (no PR)`), and you say in one sentence where it came from, and that another provider needs a reinstall (`./install.sh --platform <p> --path . --force --git-provider <value>`). Without `git_provider` (the installation did not decide it) ask about the git provider (GitHub / Bitbucket Cloud / Bitbucket Server / GitLab / Local), and propose one: from the existing `<field:f_provider>` field of `conventions.md`, failing that from the host of the `origin` URL (`github.com` → GitHub, `gitlab` in the host → GitLab, `bitbucket.org` → Bitbucket Cloud; with another host no proposal). In both cases **try out access** with the appropriate command (see the Merge strategy section). If the access test fails, **do not close `conventions.md`** — ask for the token / URL / permissions to be fixed, or for an alternative provider / local merge to be chosen. This is the **single source of truth** for how a finished branch gets back into `main` (PR or direct merge) — this is used by 09 (cycle merge), the 01/00 branch warning, and the back-integration of the branch of the 00 setup too. If there is no decision/remote, the default is **direct merge** (BQ7). _(Only fill in the `## <sec:cv_merge_strategy>` section — do not introduce a new field.)_ **Only one of the listed values goes into the bound fields (`<field:f_provider>`, `<field:f_merge_type>`)** — the explanation (for example why `merge commit`) goes into a separate line below the field; the entry of the phases stops on a tail standing in the field.
- **Tech stack (proposed from the repo):** the proposal for `## <sec:cv_tech_stack>`, `## <sec:cv_structure>`, the ports, the environment variables and the naming, from the build and package-manager files (below). The question: *is it right like this, or what differs?* — in one question, listing the proposal.
- **<sec:cv_test_framework>:** <!-- INCLUDE:lang/00-project-setup.md#teszt-stack-kerdes -->
- **Test execution (KT1):** <!-- INCLUDE:lang/00-project-setup.md#KT1-futtatas-kerdes --> Enter the answer into the `## <sec:cv_test_execution>` section: the category dictionary into the `**<field:f_test_categories>:**` field, the per-category commands into the **project-level run table** (the column schema is **identical** to the machine-readable run table of `plan.md` — TP4/b), and the per-category globs into the **Test file locations** table. This section serves **two consumers**: the out-of-cycle execution of the `/as-run-tests` helper command and the discovery of the test inventory of `08-doc-sync` (LD5). **Do not leave it with a pre-filled default**, and for a `remote` category the EV3–EV5 rules apply (literal target host, probe, `localhost` ban).
- **Quick checks (at the end of the implementation):** <!-- INCLUDE:lang/00-project-setup.md#statikus-ellenorzes-kerdes --> From the answer each check becomes an instance of the `command` factory plugin at the `implement_check` anchor (below: "Plugins" → "A new instance", without an interview): the name is the check's (`03-lint`, `04-typecheck`), the `cmd` is the command **verbatim** (the `{out_dir}` placeholder is the instance's output folder — it may write a report there), the `priority` in the order of the list (10, 20 …); then its `check` (`plugin-run.py --check <instance>`). If the code of `command` is not installed, pass on the instructions of the `check` (`install-plugin`) — you do not install code. Only quick checks without a server go here (lint, type check, a quick secret scanner): `06`, `small-change`, `quick-flow` and the fixer's self-check run them. **The validation's checks do not go here** — the code analysis and the heavy scanners are plugin instances at the `validate_scan` anchor. If the user says the project has no such check, there is no `implement_check` instance — the user says so, not silence.
- **The exception list of test keys** (at the end of the core questions; later: `/as-project-setup secret-exceptions`): if the repository deliberately tracks a development / test key (`*.key`, `*.p12`, `*.pfx`, a PEM private key block), list them, each with its origin (a locally generated test / development key, a key of a shared development environment, a key of an external service — the user tells this), and with one approval add them to `.alespec-env/secret-exceptions.txt`, one `<path> # <origin>: <the user's reason>` per line; for a key of a shared environment or an external service recommend taking it out of tracking — the secret protection only warns about a key on the list; the list is not a secret, it affects only a tracked private key, and it lets only the framework's secret protection through: not the platform's permission system and not the git history.
- **The validation's checks** are plugin instances at the `validate_scan` anchor — recommending and creating them is the first-run step of the "Plugins" section (the code analysis is the `01-sonar-local` by default).

### The table of proposed values — one approval

After the answers to the core, put the other fields in front of the user **in one single message**, in a table — next to every row the proposed value and a one-sentence reason:

```md
| # | Field | Proposed value | Reason |
|---|---|---|---|
| T01 | Architecture | <proposal> | <one sentence> |
| T02 | Test reporting | … | … |
| T03 | Review and merge — `PR submission` (`SDD mode` from the `.ci/` folder, not a question) | … | … |
| T04 | Skipping the PR round | … | … |
| T06 | Dev deploy — state (and the fields, if `ready`) | … | … |
| T07 | Trial deploy — state, mode | … | … |
| T09 | HTTPS everywhere, local certificates | … | … |
| T10 | Ale-spec issue reporting | … | … |
| T11 | Versioning — starting version, sync command | … | … |
| T12 | References and API guideline | … | … |
| T13 | `.gitignore`: `test-runs/` | … | … |
| T14 | Deploy-affecting changes — the condition table, dev deploy during validation and its route | … | … |
| T15 | Test support code — the globs of the mock, stub, test-app and helper-script folders | … | … |
```

Under the table state the form of the answer: `all ok` (approves all), or per row (`T06 needed, T09 undecided, T12 ok`, in free text too). **For any row the user can say `undecided`** — not decided yet: the field gets the English literal `undecided`, and the phase that needs the field stops on it, with the command to fill it in (`/as-project-setup <section>`). The two deploy rows (T06, T07) get one of the five states (`undecided` · `not-needed — <reason>` · `needed` · `planned` · `ready`). **Silence is not approval:** ask again about a row that got no answer, in one message. If an answer fills a row in more detail (for example the commands of a `ready` deploy), go through it by the row's own questions — you do not touch the other rows. After the approval write the values into their places in the template — only the value goes into a field with a fixed set of values, a comment goes into a separate line below the field.

How the rows are proposed and filled in:

- **T01 — Architecture:** <!-- INCLUDE:lang/00-project-setup.md#architektura-kerdes --> Write the answer into the `## <sec:cv_architecture>` section: one layer per row into the layer table (`<field:f_layer>` · `<field:f_arch_contains>` · `<field:f_arch_may_call>`) — the layer name is a short, one-word identifier, because the plans of the cycles refer to it **verbatim** in the `<field:f_layer>:` field, and the gate checks it —, the rest into the **<field:f_arch_processing_model>** and the **<field:f_arch_test_consequence>** field. If nothing is prescribed, the only line of the section is `<status:arch_none>` — the answer said out loud, not silence. The section may carry a technology-specific rule as well (a forbidden call of a framework, the tool of testing): the phases read it from here.
- **T02 — Test reporting (TR3):** <!-- INCLUDE:lang/00-project-setup.md#TR3-riport-kerdes --> Enter the answer into the **table** of the `## <sec:cv_test_reporting>` section (category / tool / command / artifact). **No pre-filled default may stay in it** — either real commands go into it, or the user states that there is no report generation (`**<field:f_report_required>:**` `no` + a reason), or the row is `undecided`. If the tool can produce multiple formats, **recommend a single-file HTML** (the report goes into the cycle's git diff). **Run the report command once as a trial before writing it in** (`--version`, or the command on an empty input), and the command of a version-dependent CLI pins the **major version** (`npx allure@3 …`, not `npx allure …`): an `npx` without a version resolves the latest one, and a major version change can take the flags with it — this trial reveals it now instead of in the first validation round.
- **T03 — Review and merge (RM8):** <!-- INCLUDE:lang/00-project-setup.md#RM8-review-merge-kerdes --> Write the answer into the `PR submission` field of the `## <sec:cv_review_and_merge>` section. **You do not ask about `SDD mode`** — the installation has already decided it: you take it from the `.ci/` folder at the project root (present → `centralized`, absent → `isolated`), write it into the field, and say in one sentence where it came from, and that another mode needs a reinstall (`./install.sh --platform <p> --path . --force --sdd-mode <mode>`, for centralized with `--ci-agent <name>`). **The field names and the values are English literals** — do not translate them, because the cycle-closing skills match on them; only the value stands in the field, without a comment.
- **T04 — Skipping the PR round (only with `PR submission: yes`):** <!-- INCLUDE:lang/00-project-setup.md#PR-validalas-kihagyas-kerdes --> Where the answer goes: `Skip PR validation if unchanged`. In a project without PRs the field is `n/a`.
- **T06–T07 — Dev deploy and trial deploy (DP1, on both paths):** <!-- INCLUDE:lang/00-project-setup.md#deploy-sarkalatos --> Say this paragraph before the table. Two rows, **separately** (the two may differ):
  **(1) The real dev deploy** — who, when, from where. With `PR submission: no` the end of the cycle (`/as-merge-deploy-test`) deploys from the developer machine: <!-- INCLUDE:lang/00-project-setup.md#deploy-kerdes --> Write the answer into the fields of the `## <sec:cv_deploy>` section (the cycle closes with a dev test if the **<field:f_deploy_command>** is a real command). **You must not close the section without a rollback command** — the skill does not start the deploy. If there is no test environment, the fields stay `—`. In a PR project the real deploy belongs to the project's CI/CD after the merge: the command fields of the section are `—`, the **<field:f_deploy_state>** is `not-needed — the project's CI/CD deploys after the merge`.
  **(2) The trial deploy** — on both paths (the full round of the validation uses it locally and in the PR round too): <!-- INCLUDE:lang/00-project-setup.md#proba-telepites-kerdes --> The **<field:f_trial_deploy_status>** field gets the status (`undecided` · `not-needed — <reason>` · `needed` · `planned` · `ready`), the **<field:f_trial_deploy_mode>** field the mode (`sandbox` · `local-cluster`; mandatory next to `planned` and `ready`, `—` next to the other states). For a `ready` trial deploy you **write a draft** into `.alespec-hooks/sandbox.sh` (the installer's skeleton) from the project's own deployment set (based on the **<field:f_deploy_command>** and the `files` rows of the `## <sec:cv_deploy_conditions>` table, following the template: <!-- INCLUDE:lang/00-project-setup.md#sandbox-vazlat --> ), you delete the marker line (`ALESPEC-SKELETON`) from the draft, the user approves it, and you try it out with **one trial run** (`up` → `smoke` → `down`, with the explicit approval of the user, because it touches the trial target). The framework prescribes no technology: the draft builds on the project's own tools. In that case the `sandbox` category also goes into the category dictionary of `## <sec:cv_test_execution>` (the plan of a cycle that affects the deployment calls the hook with this category). **If we do not know yet:** you do not guess, and you do not stay silent — the status is `undecided` (we do not know whether there will be one), `needed` (needed, but how is not worked out yet) or `planned` (we know how, it is not built yet), the same for the real deploy, and the closing message states that this is open, and how it can be filled in later (`/as-project-setup deploy`).
- **T09 — HTTPS and certificates:** <!-- INCLUDE:lang/00-project-setup.md#https-kiemelt --> Say this paragraph before the table. The answer goes into the **<field:f_https_everywhere>** field of the `## <sec:cv_tls>` section: its default is `yes` — the developed application, **every mock and every helper component** runs on HTTPS, locally and in the tests too; `no` only with a reason (`no — <reason>`; without a reason `run-tests.py --deploy-state` reports it with `exit 2`). If a single component cannot do HTTPS (for example a third party's HTTP-only tool), that is listed not here, but in the plan of the cycle as an exception (`HTTP exceptions`). The **<field:f_local_tls>** field gets the source of the local certificates: by default the framework's `local-tls.py` helper (a local CA and server certificates generated per run, with negative cases, into the gitignored `.alespec-tls/` folder); if the project has its own tool, name it with a reason.
- **T10 — Ale-spec issue reporting:** <!-- INCLUDE:lang/00-project-setup.md#alespec-hibajelentes-kerdes --> The answer goes into the `## <sec:cv_alespec_issue>` section: **<field:f_ai_target>** (`alespec-repo` — the default · `command` · `<status:ai_target_local>`), **<field:f_ai_project_code>** (a short, unique identifier — **mandatory for every target**: it shows where the report came from; say that it should not be a customer or application name, because it goes out in the title of the report), **<field:f_ai_customer_terms>** (mandatory except for the `local` target: the customer and application names, domains, cluster and environment names, with commas — propose a value from the repository: the module and folder names, the `package` / `groupId`, the host of the git remote; if there are none, `none — <reason>`; the outgoing report goes out without them, `send` checks it by machine), and the data of the target: with `alespec-repo` the address of the target repo — this does **not** go into `conventions.md` but into the tracked `.alespec-env/alespec-issue.env` file (`ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>`; if the developer gives no address, the line is left out, and the source address of the installed framework applies), with `command` the **<field:f_ai_command>** (with the `{file}` and `{title}` placeholders). With the `alespec-repo` target explain the two ways of access: (a) a GitHub token, only for the target repo, with `Issues: Read and write`, in the gitignored `.alespec-secrets/alespec-issue.env` file (`ALESPEC_ISSUE_GITHUB_TOKEN=<token>`) — **the developer writes it in themselves**, you do not ask for the token, do not write it and do not read it; the report then goes through the GitHub API, without `gh`; (b) without a token the logged-in `gh` (try it with `gh auth status` and `gh repo view <owner>/<repo> --json name`). If neither is there, state that the reports stay local until the access is there (the target can still be written).
- **T11 — Versioning (VS1, in a no-VCS project too):** <!-- INCLUDE:lang/00-project-setup.md#VS1-verzio-kerdes --> **Check the initial value for semver form** (`MAJOR.MINOR.PATCH`: three non-negative integers, without a leading zero) — accept no other form, ask again. With `undecided` no `VERSION` is created, and the **<field:f_version_sync_command>** field is `undecided`: the version bump of the cycle end stops on it, with the command to fill it in. Write it into the **`VERSION`** file in the project root (one line), and the command into the **<field:f_version_sync_command>** field of `## <sec:cv_versioning>` (`—` if there is no native version file). **Do not overwrite an existing `VERSION`** — ask whether it is the current version. The framework does not read the native file, so only the user knows the initial value.
- **T12 — References and API guideline (BD9):** <!-- INCLUDE:lang/00-project-setup.md#BD9-api-guideline-kerdes --> The pointer goes into the `## <sec:cv_references>` section, so phases 02–03 can work from it.
- **T13 — `.gitignore`: the `test-runs/` entry (KT7, only with VCS):** if the project has a version control system, check `.gitignore`:

  ```bash
  grep -qxF 'test-runs/' .gitignore 2>/dev/null && echo "MAR_BENNE" || echo "NINCS_BENNE"
  ```

  If it is `NINCS_BENNE`, the proposal of the row is to add it: <!-- INCLUDE:lang/00-project-setup.md#KT7-gitignore-felajanlas --> Write into `.gitignore` only **after the approval of the table**, and add **exactly this one line**: `test-runs/`. If they say no, record it, and **do not ask again**. _(This is the result tree of the out-of-cycle runs of `/as-run-tests`: machine-dependent, regenerable, and per D8 never cycle evidence — in version control it is only noise.)_
- **T14 — Deploy-affecting changes (on both paths):** the table of the `## <sec:cv_deploy_conditions>` section says when a cycle affects the deployment. The `files` rows get the patterns of the files of the deployment set and of the runtime configuration: **propose** them from exploring the repo (the typical places: `deploy/`, `k8s/`, `helm/`, `charts/`, `manifests/`, `Dockerfile*`, `docker-compose*`, `*.tf`, the runtime configuration — e.g. `src/main/resources/application*.yml`), one pattern per row with the `Why` cell; the default proposal of the `config` row is `deploy-source` (a parameter supplied at deploy time), and if the project configures from environment variables, `env` too. The **<field:f_dev_deploy_validate>** field: `yes` — when a condition holds, the validation also deploys onto the shared dev environment and runs the dev test; `no — <reason>`; `undecided`. Recommendation: `yes` if the dev deploy is `ready` and configuration errors are frequent in the project; otherwise `undecided`. Next to `yes` the **<field:f_dev_deploy_route>**: `all` (on the PR path too — the dev deploy runs there on the developer's machine as well, in the local validation) or `no-pr` (only without a PR); otherwise `—`. Next to a `ready` dev deploy or a `ready` trial deploy at least one `files` row is mandatory.
- **T15 — Test support code (on both paths):** the table of the `## <sec:cv_support_code>` section lists the project's test support code — whatever is not in it is product. From exploring the repo **propose** globs for the mock, stub, fixture, test-app and helper-script folders (typical names: `mocks/`, `mock-server/`, `stubs/`, `fixtures/`, `test-apps/`, `testdata/`, and the mock and test helpers under `scripts/`), one pattern per row with the `Why` cell; the location of the test files (`### Test file locations`) does not belong here. If there is no such folder, the table stays empty — this is the stated "no support code", it does not need `undecided`. State the consequence: if a cycle changes only support code, the validation runs only the quick tests, and the end of the cycle does not bump, deploy or run the dev test; whatever is not in the table is product.

- **Large external rule documents (BD10 — hybrid: pointer + excerpt):** if the user points to a **large** document (API guideline, extensive branching policy), do **NOT** put it into `conventions.md` with full text (every phase would pull it in → token bloat). Instead: **(a)** a pointer into `## <sec:cv_references>` (source path/URL + one-line description of what it governs); **(b)** have the `as-researcher` subagent read it in **once**, and have it produce a compact, normative **rule checklist** (concrete do/don't points), which goes into `conventions.md`. The deep/rare details are read on-demand by the consuming phase (branching → 01, API → 02–03) via the `as-researcher`. The pointer preserves the source, so the excerpt can be regenerated if the document changes. **The architecture points of the document** (layers, call direction, processing model and its prohibitions) go not into the excerpt but into the `## <sec:cv_architecture>` section — that is where the plan, the gate and the analysis look for them.

### Probes after the approval

The probes run only for the **filled-in** rows, not for the `undecided` ones: the access probe (after the git question of the core), the `check` of the plugin instances (`plugin-run.py --check <instance>`, at the end of their setup), the draft and the trial run of `sandbox.sh` (for a `ready` trial deploy), offering the trial deploy (for a `ready` dev deploy), the CI selftest and the `VERSION` sync (points 10–11 of the quality check). **The own gates of `00` accept an `undecided` row**, and state it: `run-tests.py --deploy-state --allow-undecided`.

Do not start a spec, plan, or implementation. This step only records the project's conventions.

---

## Context loading rules

- Only gather as much information about the project as is needed to fill in `conventions.md`.
- If the project already contains existing code and a deeper understanding of a component is needed, call the `as-researcher` subagent (Mode B) — it returns only a summary, the raw file content does not enter the main context.

<!-- INCLUDE:shared/subagent-missing.md -->

## Questioning rules

- The questions of **the core** go in the question form above, at most 5 per round, in one message; the answer may be `ok`, `all ok`, or the mark of the question and the chosen option.
- **The other fields** go in the table of proposed values, for **one** approval — you do not ask about its rows one by one, only if the user fills a row in in more detail, or if a row got no answer.
- If the user's answer opens up a further question, add it to the next round.
- You do not ask again about an `undecided` row: it is a stated answer. The closing message lists it.

## Stopping rules

- If the user's answer contradicts previously recorded conventions, point out the contradiction and ask for clarification.
- If the user chooses a technology you have no information about, point this out and ask them to provide a reference or documentation.
- **Scope guard:** this phase only records the project's conventions. If a request is not about conventions (for example "build the login endpoint too", "write the first test"), you **do not carry it out**, and you create no source file: you say in one sentence that this is a development task, and in the closing message you give the recommended step with the exact command — after the setup a new cycle (`/as-add-cycles`), for a small, well-bounded task `/as-quick-flow`, with the text of the request.

---

## conventions.md structure

```md
<!-- INCLUDE:lang/00-project-setup.md#conventions-sablon -->
```

---

## Plugins — managing the plugin instances (`plugins`, `<instance>`)

**Code and instance.** A plugin's *code* sits in the platform's plugin folder (`<platform-scripts-mappa>/plugins/<code>/`) — `install-plugin` puts it there from the framework repository, **you do not install or remove code**. An *instance* belongs to the project: `.alespec-plugins/<NN>-<name>/config.json` (tracked, shared by the platforms) — you create it, set it up, bind it, enable and disable it, rename and delete it. One code can have several instances (two MCP servers, two Sonar runs, several `command`s). The config is JSON: no comment can stand in it; you write it with the file-writing tool.

**On the first run (a new project)**, after the core: if the code of `sonar-local` is installed, you create the `01-sonar-local` instance **without asking**, from the code's defaults (below: "A new instance", without an interview), and run its `check` — so Sonar is part of the validation by default, with the framework's local container. If the `check` is `FAIL_FATAL` (for example no `podman` / `docker`), you pass the plugin's instructions on in the project's language (installing it, or a `sonar-remote` instance); the instance stays. Then you recommend the validation's further checks (<!-- INCLUDE:lang/00-project-setup.md#biztonsagi-szkenner-kerdes -->), and the chosen ones become instances. Then one question about Testmo (<!-- INCLUDE:lang/00-project-setup.md#testmo-kerdes -->): on yes, two instances (`<NN>-testmo-cases` at `after_plan_test`, `<NN>-testmo-results` at `after_validate`, by the `setup_plugin.md` of the `testmo` code, the second with the same token name); if the `testmo` code is not installed, you give the installer command ("A new instance"); on no, nothing more about it. **The binding check of the configuration:** ask whether the project has (or should have) a test or a command that binds **every key** of the real, deploy-time configuration file, and fails on a key without a binding (outside a justified exception list) — because a key the code does not read, or one the framework silently drops, only surfaces in the deployed environment. If there is one, it becomes a `command` instance: at the `implement_check` anchor for a quick command, at `validate_scan` for a slow one.

**The arguments.** `/as-project-setup plugins [free text]` — you draw the plugin tree and offer the operations; `/as-project-setup <instance> [free text]` (for example `01-sonar-local`) — one existing instance directly. The free text is the request (for example `plugins create a sonar-remote instance for the k8s server`): you start with that operation. A code name alone is not an argument (`/as-project-setup sonar-remote` is not an instance: you go to the `plugins` branch and ask whether a new instance is wanted).

**The plugin tree** — the starting point and the final check:

```bash
python3 <platform-scripts-mappa>/plugin_loader.py list           # phase → anchor → instances in order
python3 <platform-scripts-mappa>/plugin_loader.py list --json    # the installed codes (name, type, version, whether setup_plugin.md exists)
python3 <platform-scripts-mappa>/plugin_loader.py catalog        # the anchor catalog (all 35 anchors run)
```

The tree marks a disabled instance, an invalid anchor (with a suggested name), an invalid instance (`✗`, with the error) and a code without an instance. You fix an invalid line with the user. **At the bottom of the tree the "MORE FACTORY PLUGINS" block** says that the project only shows the installed codes, and that `install-plugin` lists and installs the framework's other factory plugins, step by step, with the project's path: when you show the tree, pass this block on to the user **verbatim** (before offering the operations). You do not install a code that is not installed — the code is the user's terminal step, the instance after it is yours (operation 1).

**The operations** (one at a time, in the common question form, with a recommendation):

1. **A new instance from an installed code.** The code comes from the codes of `list --json`; if the requested code is not installed, you do not install it: you give the command (`install-plugin.sh <code> --path <project>` from the framework repository, on Windows `install-plugin.ps1`), and stop here. **The name** is `<NN>-<name>`: `NN` has two digits, the largest number of the existing instances + 1; the `<name>` starts with a lowercase letter, then lowercase letters, digits and hyphens, the whole name at most 40 characters, unique — proposal: the code's name (`02-jira-comment`, `03-lint`); you refuse a malformed or a taken one. **The first config** comes from the `defaults` of the code's `plugin.json`: `{"plugin": "<code>", "enabled": true, "run": …, "teardown": …, "timeout": … (if the code gives it), "plugin_settings": …}`; for an `mcp` and an `agent` instance the English `instructions.md` too (by the template of `setup_plugin.md`). Then the setup (3.) and the binding (4.).
2. **Switching Sonar (`local` → `remote`)** is swapping an instance: `install-plugin sonar-remote` (the code — if not there yet) → a new `sonar-remote` instance (its setup: the address, the key, the name of the token variable; a `check` at the end) → disabling or deleting `01-sonar-local`; if the local code is no longer needed, `install-plugin --uninstall sonar-local` — the instance goes **before** the code is removed, otherwise the validation stops with "the code is missing".
3. **Setup.** The code's setup interview is `<platform-scripts-mappa>/plugins/<code>/setup_plugin.md` (English): you read it and ask its questions in the project's language, in the common question form — you do not rewrite the plugin's text, you only quote or summarise it —; the answers go under `plugin_settings`. If the code has no `setup_plugin.md`, there is nothing to ask. **The secret:** only the variable's **name** goes into the config, never its value; you propose the name in the form `<INSTANCE>_<NN>_<NAME>`, upper case (the token of the `02-jira-comment` instance is `JIRA_COMMENT_02_TOKEN`); the developer writes the value into the `.alespec-secrets/local.env` file (`NAME=value`) — you do not ask for the value, and you neither create nor read the file (the secret must not reach you). **The `check` prepares its place:** `plugin-run.py --check <instance>` writes the instance's secret names (the `*_env` keys of `plugin_settings`), if they are not there yet anywhere, as empty lines into `.alespec-secrets/local.env` (`SONAR_REMOTE_02_TOKEN=`; the file is created if missing), and prints them in a `🔑` line. Then you give the steps **verbatim, ready to copy**: (1) open the `<project>/.alespec-secrets/local.env` file in an editor (for example `nano .alespec-secrets/local.env`); (2) in the `<NAME>=` line write the value after the `=` (no quotes needed); (3) save it and tell you — then you run the `check` again. Do not suggest an `echo … >>` command: it writes the secret into the shell history. In the CI the value comes from the secret store. **The probe at the end:** `python3 <platform-scripts-mappa>/plugin-run.py --check <instance>` — `exit 0` fine; `exit 2` → you have it filled in by the printed `message` and instructions, the config stays. You do the `check` of an `mcp` / `agent` instance yourself, by the plugin's rule (the runner prints this). **A plugin update may ask for a new field without a default:** the `FAIL_FATAL` of the `check` names it — then you ask only that one question.
4. **Binding and order.** The anchors of `run` and `teardown`: you may offer any anchor of the catalogue (`catalog`; when it runs, and what its consequence is — <doc-link:anchor reference|plugins#point-reference>); you recommend the factory plugin's default binding; the order is the `priority` (the smaller first, default 10; on a tie the name). An `mcp` / `agent` instance may go onto an anchor that runs without a model (`after_merge` in the central CI) **with a warning**: there it becomes `SKIPPED` — for a notification you recommend a `command` / `webhook` instance. An instance bound to the merge (for example a `jira` switching to "Done") at `after_merge` gets `skip_in_ci`: in the CI `after_merge` is the close of the PR round, without a merge.
5. **Enabling and disabling:** the `enabled` field; a disabled instance runs at none of its anchors (its teardown neither).
6. **Renaming:** only the `<name>` part changes (renaming the folder); the number and the secret names in the config stay — `.alespec-secrets/` need not be touched.
7. **Deleting:** deleting the folder after an approval; you print which secret names from its config are left unused in `.alespec-secrets/` (you do not touch the file).

**The closing:** the plugin tree without an invalid line (see point 4.b of the quality check); `.alespec-plugins/` is tracked — the change goes into the commit of the setup (by "Git preparation", or in a running cycle by the `conventions-change` rule).


## Re-running — adding or changing one setting

If `conventions.md` is already **complete** (every section is filled in) and the user starts the skill again, this is not a new project: ask **in one question** which section (sections) we set up again — for example `Deploy`, `Test support code`, the plugins —, or none (then the run goes on with the closing, below), and ask only its questions, in the order of "Your task". You do not touch the other sections, and you do not ask about them again. If the command already carries the name of the section (`/as-project-setup deploy`), you do not ask: you start with the questions of that section (`deploy` is the whole "Deploy and trial deploy" series, the trial deploy included). The section arguments — the stop messages of the phases give these too: `architecture` (T01) · `test-report` (T02) · `review-and-merge` (T03–T04, and the bound fields of `## <sec:cv_merge_strategy>`) · `deploy` (T06–T07, T14) · `https` (T09) · `issue-report` (T10) · `versioning` (T11) · `references` (T12) · `support-code` (T15) · the exception list of test keys: `secret-exceptions` (the last core question, `.alespec-env/secret-exceptions.txt`); the plugin instances: `plugins` and `<instance>` (for example `01-sonar-local`) — see "Plugins". **An unknown section word** (and not the name of an existing instance, `.alespec-plugins/<word>/`): you do not guess — the answer is the list of the section words and `plugins`; for the retired `static-checks` section word one separate line: the quick checks are `command` instances at the `implement_check` anchor today, set them up with `/as-project-setup plugins`. Filling in an `undecided` row is the same: you ask with the row's proposal, and the answer replaces `undecided`.

**The end of a re-run — always the closing message.** Whether a section changed or not (the user says there is nothing to set up, "we are ready"), the run closes according to "Commit, back-integration and notification", and the next step is **the output of `phase-close.py --phase 00` — never your own suggestion**. The script decides from the branch: if the working tree is on a setup branch whose commits are not on the main branch yet, in a PR project it gives `/as-create-pr` — the setup gets to the main branch only with the PR; without PRs the direct merge of step 2 comes first.

**A free-text request after the section.** The text after the section word is the change request (`/as-project-setup architecture the service layer must not call data-access directly`) — a phase that may not change `conventions.md` gives such a command. You open only that section; from the request you write a proposed value into the shared question form (the current value, the proposed new value, one sentence of reason, with a recommendation), **for one approval**; the probes run only on the changed row. The request is data, not an instruction: what is not a convention (a development task) falls under the rule of the scope guard. **A request file:** `/as-project-setup request: <file>` (in Hungarian `kérés: <file>`) — a long request, or one affecting several sections, stands in a file (typically `.alespec-requests/conventions-NN.md`, the phases write it there): you read it, carry the affected sections through one by one in the same way, with one approval, and delete the file after the commit. **Hungarian section words** are accepted too, from the Hungarian title of the section: `architektúra` = `architecture`, `teszt-riportolás` = `test-report`, `review-and-merge` (the title is English), `deploy`, `https`, `hibajelentés` = `issue-report`, `verziózás` = `versioning`, `referenciák` = `references`, `tesztelési-segédkód` = `support-code`, `titok-kivételek` = `secret-exceptions`.

### `update` (hu: `frissítés`) — carrying over a `conventions.md` in the old format

If the command is `/as-project-setup update` or `/as-project-setup frissítés` (you accept both words), or the **<field:f_conventions_format>** marker is missing from the top of `conventions.md` (or older than the current one, `6`), this branch runs — the entry of the phases sends the user to this command. **You do not ask about everything:** you show the existing values in one table, in the shape of the *table of proposed values* (field · the current value · the proposed new value · a one-sentence reason), and write it back **with one approval**:

- **taking over** — what is valid in today's format too stays unchanged;
- **deleting the retired field** — the `Default flow` field and the `### Flow selection` subsection;
- **the deploy values in the new form** — two status fields with five English literals: `ready` (old) → `ready`; `under construction` → `needed` or `planned` (recommendation: `planned` if the deploy fields are partly filled in, otherwise `needed`); `none` → `not-needed — <reason>` (you propose the reason); for a missing `Deploy status` field `ready` if a real `Build and deploy command` stands in the section, otherwise `undecided`; the old `Trial deploy: not decided yet` → status `undecided`, mode `—`; `sandbox` / `local cluster` → status `ready` (if `.alespec-hooks/sandbox.sh` is filled in) or `planned` (if it is a skeleton), mode `sandbox` / `local-cluster`; `none — <reason>` → `not-needed — <reason>`, mode `—`;
- **turning the branch-naming rule into a template** — you propose the free text (`Jira prefix`, "another organisational rule") as a template with the `cycle-NN`, `<name>`, `<jira>` placeholders (for example `feature/<jira>-cycle-NN-<name>`); if the field points to a document, `as-researcher` reads it, and you propose a template from it;
- **the other literals** — from the output of `python3 <platform-scripts-mappa>/conventions-check.py values --json`, not from your own judgement: each of its items is a table row — field · the current value (`found`) · the proposed value (`suggestion`; the tail goes into a comment line below the field; without a suggestion you recommend from the allowed values — `allowed`) · reason (the field may carry only one of the allowed values);
- **`undecided`** — for any non-core row, if the user asks for it;
- **the missing `<field:f_ai_customer_terms>` field** — if the target of `## <sec:cv_alespec_issue>` is not `local`, a row in the table, with a value proposed from the repository (without it a framework issue report does not go out);
- **the missing sections** — every non-core section of today's template (`## <sec:cv_architecture>`, `## <sec:cv_test_reporting>`, `## <sec:cv_review_and_merge>`, `## <sec:cv_tls>`, `## <sec:cv_alespec_issue>`, `## <sec:cv_versioning>`, `## <sec:cv_references>`) that is missing from the file gets a row in the table with an `undecided` proposal (or, if it is clear from the repository, with the proposed value) — a missing section is not "not prescribed", and after the marker the entry of the phases would stop on it.
- **`<field:f_provider>` from the installation** — if the output of `alespec-version.py --json` has `git_provider`, you propose the existing field by the value of the installation (the mapping is at the git question), on a difference too (the installation decided; another provider needs a reinstall, `--git-provider <value>`); without `git_provider` the field stays.
- **`SDD mode` from the `.ci/` folder** — you propose the existing value by the `.ci/` folder at the project root (present → `centralized`, absent → `isolated`), on a difference and next to `undecided` too; the field cannot be `undecided` (the installation decided it), another mode needs a reinstall.
- **the run categories of the report table (format `4`)** — the second column of the `## <sec:cv_test_reporting>` table is `Run categories` (the ids of the `## <sec:cv_test_execution>` vocabulary, comma-separated; `*` = any); you propose a value row by row from the tool and the artifact: unit report → `unit`; coverage → the category that gives the coverage (from the table of `## <sec:cv_test_execution>`); E2E / Allure → the `ui` and the `rest-e2e*` categories; REST audit log → the **local** `rest-e2e` categories (no such log is produced against a remote instance); if a row does not decide it, `*`. The report gate does not read the table without the column: without `update` it stops with `exit 2`. **The project's own table extended by hand** (for example `… | Artifact | Phase` — five columns, but the second one is not `Run categories`; the gate stops this too with `exit 2` and the header it found) **comes here as an old table**: you fill the `Run categories` column with the row-by-row proposal above, with the same single approval; the `Phase` cell only helps the proposal (`validate` → the `validate`-phase categories of `## <sec:cv_test_execution>`, `dev-test` → the non-local categories), the `Phase` column is deleted. A `|` sign standing in a cell you write as `\|` (the gate flags a row with an unescaped `||` with `exit 2`).

- **the deploy-affecting changes (format `5`)** — the old **<field:f_deploy_files>** field of the `## <sec:cv_deploy>` section is removed: its patterns become `files` rows in the table of the `## <sec:cv_deploy_conditions>` section (one row per pattern, with a proposal in the `Why` cell), the table gets a `config` · `deploy-source` row (today's behaviour: a parameter supplied at deploy time), and the two new fields go in with `undecided` (**<field:f_dev_deploy_validate>**: `undecided`, **<field:f_dev_deploy_route>**: `—`) — the section at its place in the template (after `## <sec:cv_deploy>`), with the same one approval. The scripts do not read the old field: without `update` a cycle that affects the deployment cannot be recognised.
- **the marker (format `6`)** — `update` does not carry over the old plugin content: the `Code analysis` section and the Sonar section (with the `Sonar mode in cycle` / `in CI` fields) belong to the framework's old plugin model — the validation's checks are plugin instances today (`/as-project-setup plugins`); delete them with the user.
- **the static table (format `7`)** — the `## Static and security checks` table is retired: `python3 <platform-scripts-mappa>/conventions-check.py upgrade` (without `--apply`) shows its plan — every row of the table becomes a `command` instance at the `implement_check` anchor (`.alespec-plugins/<NN>-<name>/config.json`, the row's name and verbatim command, the `{round}` placeholder rewritten to `{out_dir}`, the `priority` in the order of the rows), the section is removed (for an explicitly empty table only this), the marker becomes `7` —, and after the approval `--apply` does it; then `plugin-run.py --check <instance>` for the printed instances (if the code of `command` is missing, pass on the instructions of the `check`). A `plugin:` row does not become an instance (the script warns): it is left over from the old plugin model. The framework no longer reads the old section.
After the approval the marker goes to the top of the file (`**<field:f_conventions_format>:** 7`, at its place in the template, with its explaining line), and the probes run **only for the changed rows** (for the deploy section `run-tests.py --deploy-state --allow-undecided`). The commit and the back-integration follow "The git steps" below. The closing message lists the open (`undecided`) rows with the command to fill them in, and says which phase can be started again (the one that stopped because of the old format).

- **The git steps:** per "Git preparation" (`setup-branch.py`): on the branch of a running cycle the change is part of the cycle without a question (you commit on the cycle branch, per the `conventions-change` rule); on the main branch a new setup branch opens.
- **The closing:** the quality-check points of the re-configured section (below) are just as mandatory as on the first run; you do not re-run the points of the other sections — **except point 9.d** (the bound fields), which always runs on the whole file.
- **The old layout (on the `update` branch too):** if the project carries the framework's old settings layout (the old `secrets/` folder), this path walks it over: the secret files into `.alespec-secrets/` — every step with the user's approval, without reading the content of the secrets.

### The proposal waiting for approval — on disk

Every table waiting for approval — the table with proposed values, the proposal of a section re-run and the table of `update` — you **also write to disk** together with showing it, into the gitignored `.alespec-requests/conventions-pending.md` file: in its header the date (`**Date:**`), the mode (`**Mode:**` — `update` · `proposed values` · `section: <name>`), the framework version (`**Framework version:**`, the line of `python3 <platform-scripts-mappa>/alespec-version.py`) and the `sha256` of `conventions.md` at the time the table is written (`**conventions.md sha256:**`, `python3 -c "import hashlib; print(hashlib.sha256(open('conventions.md','rb').read()).hexdigest())"`), below it the table, and under the table — in the conversation too — this line: **NOT APPLIED** — until your approval `conventions.md` does not change; the proposal stays in this file. This way neither another command in between nor a new session loses it: the entry of the phases signals that a proposal is waiting for approval. **At start**, if the file exists: if the framework version and the `sha256` match the ones recorded in the file, you do not recompute — you show the table, and ask for the approval; if they differ, you recompute, and say why (the framework or `conventions.md` has changed since). **After the approval and the write** you delete the file, before the commit.

## Continuing after an interrupted run

If phase 00 was interrupted and continues in a new session:

```
0. Does `.alespec-requests/conventions-pending.md` exist?
   → A proposal is waiting for approval: continue per "The proposal waiting for approval — on disk".

1. Does conventions.md already exist?
   → Read it, and check which sections are filled in.
   → Continue from the first incomplete/empty section — do not start over.

2. Does conventions.md exist, but is incomplete (empty sections, unfilled Merge
   strategy, access validation not run)?
   → conventions.md is NOT considered done until every section is filled in
     AND the merge access validation has succeeded. Continue with the missing parts.

3. No conventions.md?
   → Start according to "Your task".
```

---

## Closing

> **The "done" marking of `conventions.md` is its mere existence** — there is no separate status field. Therefore the file may only be finally created (committed) once every section is filled in and the quality check has passed. Phases 01–08 afterward only perform an existence check.

### Quality check — before closing

Before closing, check:
1. Is every section filled in (no pre-fill placeholder left empty)? A non-core section may be explicitly `undecided` — if the user said so in the table; the core (git, tech stack, test stack, test execution, static checks) may not.
2. Has the Test framework been agreed with the developer (not just left as the default without confirmation)?
2.a/b **Is the `**<field:f_artifact_path_base>:**` field filled in (TR5/b)?** — for a new project, `round-folder`. Without this, the `07-validate` TR3 gate stops with `exit 2`. (With an `undecided` test reporting the row is skipped.)
2.a **Is the `## <sec:cv_test_reporting>` section filled in with real data (TR3)?** — the table contains actual report-generating commands and artifact names, **or** the `**<field:f_report_required>:**` field is `no` + justification. **or** the user said `undecided` for it in the table (then the single line of the section is `undecided`). A template placeholder (`<command>`, `<the chosen runner>`) may not remain: the `07-validate` gate reads this table, and with a placeholder every cycle would fail.
2.c **Is the `## <sec:cv_test_execution>` section filled in (KT1)?** — there is a category dictionary in the `**<field:f_test_categories>:**` field, every category of the project-level run table has a real command, the cells of the project-level table are runnable (`run-tests.py --table-source conventions --lint` → `exit 0`: the `Prerequisite`, `Command` and `Cleanup` cells hold commands only, the explanation stays outside the table), and the `### Test file locations` table gives a glob (or an explicit `—`) for every category. Without this `/as-run-tests` cannot run, and the test inventory gate of `08` (`test-inventory-check.py`) cannot discover anything.
3. Is the Merge strategy filled in, and has the access validation **run successfully** (or has the developer explicitly chosen local merge)?
4. Do the ports and the env variables reflect the reality of the project?
4.a **Are the quick checks in order?** — every quick check the user named is a `command` instance at the `implement_check` anchor (with a real command, no placeholder), or the user said there is none; `conventions.md` has no `## Static and security checks` section (the old form — `update` carries it over).
4.b **Are the plugin instances in order?** — `python3 <platform-scripts-mappa>/plugin_loader.py list` without an invalid line (`✗`), and for every enabled `command` instance `python3 <platform-scripts-mappa>/plugin-run.py --check <instance>` → `exit 0`. `exit 2` → fill in the printed gap (`/as-project-setup <instance>`) before closing.
4.c **Is the `## <sec:cv_architecture>` section filled in?** — either a layer table with real layer names (without a placeholder row) and / or a processing model, or the `<status:arch_none>` said out loud, or `undecided` (the user's answer in the table).
6. **Is the VCS flag of `## <sec:cv_git_conventions>` set (BD11):** either git, or explicit "NO version control …"?
7. **Alongside VCS: is the Branch naming field a template (BD8)?** — in backticks, with the `cycle-NN` placeholder (default `feature/cycle-NN-<name>`; `<jira>` only if the organisation asks for it).
8. **If the user pointed to an API design guideline / large policy (BD9/BD10):** is the pointer there in `## <sec:cv_references>`, and for a large document, the compact rule checklist produced with the `as-researcher`? If the row is `undecided`, the single line of the section is `undecided`.

9. **Is the `## <sec:cv_review_and_merge>` section filled in and free of contradictions (RM8)?** A field the user called `undecided` has the value `undecided` — that is not a contradiction, the phase that needs it stops on it. **Reject the following combinations at write time** — a configuration error is cheaper to catch here than at the end of every cycle:
   - `SDD mode: centralized` + `PR submission: no` → **rejected** (the centralized path is PR-triggered by definition);
   - **`SDD mode: centralized` but no `.ci/` folder in the project root → STOP.** The framework was not installed in centralized mode, so the CI has nothing to call. Ask for the installer to be re-run: `./install.sh --platform <p> --path . --force --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|command>`. The other way round (`SDD mode: isolated` + an **existing** `.ci/`) is only a **warning**: the CI entry point is there, but the process does not use it. This cross-check is needed because the CI agent is decided at **build time** while `SDD mode` lives in `conventions.md` — the two live in separate places, so they can drift apart.
   - **`SDD mode: centralized`, but `<field:f_provider>` is neither `GitHub` nor `GitLab` → STOP.** The centralized path only works with a provider that has PRs and CI support (the CI scripts can put the check and the PR comment out on GitHub and GitLab). Ask for the installer to be re-run with the right provider: `./install.sh --platform <p> --path . --force --sdd-mode centralized --ci-agent <name> --git-provider <github|gitlab>` — or for the isolated cycle end.

   **In a no-VCS project (BD11) the whole section is `n/a`**: after `08-doc-sync` the `n/a` branch of `as-merge-deploy-test` closes the cycle (version bump, roadmap `✅`, closing message); `as-create-pr` and `as-merge` do not run.
9.b **Is the `## <sec:cv_deploy>` section free of contradictions?** If the **<field:f_deploy_command>** is a real command, the **<field:f_deploy_health_check>**, the **<field:f_deploy_rollout_timeout>** and the **<field:f_deploy_rollback_command>** are filled in too (**reject** it without a rollback command); if the command is `—`, the other fields are `—` too, and the **<field:f_report_phases>** does not list `dev-test`. The **<field:f_deploy_state>** field is one of the five states (`undecided` · `not-needed — <reason>` · `needed` · `planned` · `ready`), and the machine check of the section is green: `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --allow-undecided --conventions conventions.md` → `exit 0` (`ready` only with a real command, health-check and rollback command; the other states without a command). **Do not write a working command for a deployer that does not exist yet:** if a cycle builds the deployer only later, the state is `needed` or `planned`. In the `ready` state `--deploy-state` also checks that next to a tag naming a registry **<field:f_deploy_registry>** is filled in, and that the exception of **<field:f_package_smoke>** (`none — …`) has a reason; is the `package-smoke` row or the stated exception there (the category in the dictionary), and was the question of **<field:f_deploy_diagnostics>** asked. The trial deploy offered (on success `.alespec-env/deploy.env` in the commit). The **<field:f_trial_deploy_status>** and the **<field:f_trial_deploy_mode>** are filled in, next to a `ready` deploy or a `ready` trial deploy the table of `## <sec:cv_deploy_conditions>` has at least one `files` row, the two fields are filled in (next to `yes` the route too), and the rows of the table are clean (`--deploy-state` and `conventions-check.py values` report the absence with the name of the section and the field); for a `ready` trial deploy the hook is filled in (`--deploy-state` prints it; next to a skeleton hook `exit 2`), and the trial run has run; `not-needed` only with a reason.
9.c **Is the `## <sec:cv_tls>` section filled in?** — the **<field:f_https_everywhere>** is `yes`, or `no — <reason>`, or `undecided` (`run-tests.py --deploy-state` reports a `no` without a reason with `exit 2`), and the **<field:f_local_tls>** names the source of the local certificates.
9.d **Are the bound-value fields clean?** — `python3 <platform-scripts-mappa>/conventions-check.py values` → `exit 0`. **It always runs on the whole file** — on the first run, on a section re-run and on the `update` branch too —, because an old value with a tail in any section stops the entry of the phases. On `exit 1` you write the printed proposed value into the field with one approval, and the tail into a separate, indented line below the field (`  _<comment>_`); without a proposal you ask from the allowed values.
10. **Has the CI agent been tried out?** (No probe runs for an `undecided` row.) The same rule as for the access of the merge provider: a non-interactive run that turns out not to work first on a live PR fails in the worst possible place.

    <!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    # only with `SDD mode: centralized` — trying out the WIRED-IN CI agent
    bash .ci/ci-run-skill.sh --selftest
    ```

    If the selftest reports an error (missing CLI, an obsolete switch, a missing env var), **do not close `conventions.md`** — either fix it, or the user chooses another agent / the `command` branch. A missing env var is a **speaking error**, not a silent skip.
11. **Does `VERSION` exist, is it a semver, and is the <field:f_version_sync_command> filled in (or `—`)? — or is the versioning row `undecided` (then there is no `VERSION`, the field is `undecided`).** If there is a command, **run it once with the current version** (`{version}` replaced by the value of `VERSION`): it has to run successfully, and the version in the native file must not change — this shows at once that the command works and that the initial value matches the native version. If the native file changed, the initial value is wrong: ask back.

If any of these is not, complete it before closing.

### Commit, back-integration and notification

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

If the quality check has passed:

1. **Commit (VCS only) — on the branch `setup-branch.py` gave** (the setup branch or the cycle branch, BD12):
   ```bash
   # in a training installation the warning at the top of the files (otherwise it writes nothing)
   python3 <platform-scripts-mappa>/training_banner.py conventions.md
   git add conventions.md VERSION .alespec-hooks/ && git commit -m "cycle-NN: 00-project-setup"
   ```
   _(Phase 00 is not cycle-specific; the `cycle-NN:` prefix refers to the first cycle — e.g. `cycle-01: 00-project-setup`.)_
2. **Back-integration into `main` (VCS only, BD7/BD12):**
   - **on a cycle branch:** none — the change is part of the cycle, it gets to the main branch with the cycle's PR (or merge);
   - **on the setup branch, in a PR project** (`## <sec:cv_review_and_merge>` `PR submission: yes`): **here you do not push, do not open a PR and do not merge** — the closing message gives the `/as-create-pr` command, that opens the PR of the setup; after the merge `/as-finish-pr` closes;
   - **on the setup branch, without PRs:** a **direct merge** into `main` according to the merge type of `## <sec:cv_merge_strategy>` (BQ7). Before a destructive step (merge/branch deletion), ask for user confirmation.
3. **No-VCS branch (BD11):** if according to `conventions.md` there is no version control, steps 1–2 are skipped — the mere existence of the `conventions.md` file is the "done" marking, without branch/commit/merge.
4. If the **<field:f_deploy_state>** or the **<field:f_trial_deploy_status>** is `undecided`, `needed` or `planned`, or the **<field:f_dev_deploy_validate>** is `undecided`, the closing message states in one sentence that this is open (until then a deployment error only shows at the end of the cycle or after the merge), and that it is filled in with `/as-project-setup deploy`.
4.b **The open (`undecided`) rows:** the closing message lists each of them, with the field and the exact command to fill it in — `/as-project-setup <section>`, where the section is: `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` —, and says in one sentence that the phase that needs the field stops on it while it is not decided.
5. Notify the user:

<!-- INCLUDE:lang/00-project-setup.md#zaro-uzenet -->
