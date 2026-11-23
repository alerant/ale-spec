<!--
  The PROJECT-LANGUAGE blocks of `00-project-setup` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/00-project-setup.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only.
  The delimiter is an HTML comment and not a `##` heading because the templates
  themselves are full of `##` headings (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:conventions-sablon -->

# Project conventions

**Conventions format:** 5

_The line above is a machine marker: the framework recognises from it that this file is in today's format. Do not edit it by hand; an older format is carried over by `/as-project-setup update`. The value of a non-core field may be `undecided` (an English literal, not translated): not decided yet — the phase that needs the field stops on it, and gives the command to fill it in (`/as-project-setup <section>`)._

## Project overview

_The goal of the project in one or two sentences. What is the task of the system?_

## Tech stack

- **Language:**
- **Runtime:**
- **Framework:**
- **Package manager:**
- **Build tool:**
- **Containerization:**

## Project references

During development and doc-sync (08), the global design, API and external reference documents below are authoritative. The agent must take them into account when planning cycles and when comparing the generated documentation for drift:

- **HLD (High Level Design):** _(e.g. docs/design/hld.md, or leave it empty)_
- **LLD (Low Level Design):** _(e.g. docs/design/lld.md, or leave it empty)_
- **API specification / API descriptors:** _(e.g. docs/api/openapi.yaml, or leave it empty; if it is filled in, the DS22 Layer 2 check of 08-doc-sync compares the generated interface/endpoint inventory against it)_
- **API design guideline / API policy (BD9):** _(e.g. docs/api/guidelines.md or a URL, or leave it empty — REST conventions, versioning, error format, naming. Phases 02–03 work from this. **For a large document**, do not put the full text here: a pointer + a concise rule checklist prepared with the `as-researcher` — BD10.)_
- **Database schema:** _(e.g. docs/db/schema.sql, or leave it empty)_
- **External / business reference documents:** _(e.g. docs/poc.md, vendor documentation, business process descriptions, or leave it empty)_
- **Branching policy (BD8/BD10, if it is a large document):** _(pointer + excerpt; a small branching rule rather goes verbatim into `## Git and branching conventions`)_

## Project structure

_The root-level folders and their role. For example:_

- `src/` — main application source code
- `apps/` — standalone subcomponents
- `test/` — tests (see the details below)
- `docs/` — documentation, OpenAPI descriptors
- `specs/` — development cycle specifications

## Architecture

_The prescribed architecture of the project: the layers (components) and the call direction allowed between them, the processing model and its prohibitions. The plan of a cycle is measured against it to tell where the cycle sits (`### Architecture in the cycle`, and with a layer table, the `Layer:` field of every planned change), the gate checks the value of `Layer:` against the table below, and the analysis and the code review measure the plan and the code against it. If the project prescribes no architecture, the only line of the section is: `none prescribed`; if it is not decided yet: `undecided`._

| Layer | Contains | May call |
|---|---|---|
| _(e.g. `api`)_ | _(e.g. HTTP endpoints, request validation)_ | _(e.g. `service`)_ |

**Processing model and prohibitions:** _(e.g. "non-blocking processing; a blocking call is forbidden; the correlation id travels in the call context" — or `none prescribed`)_

**Testing consequence:** _(if it follows from the model — e.g. "the asynchronous chain is tested by awaiting its steps, with a timeout" — or `—`)_

## Development methodology

Spec-driven development. Development is split into cycles. The workflow consists of two one-off setup steps and an 8-step per-cycle loop:

**Setup (once):**
- `00` — project setup
- `01` — cycle management (`specs/roadmap.md`)

**Per-cycle loop:**
- `02` — spec (`specs/cycle-NN-<cycle-name>/spec.md`)
- `03` — plan (`specs/cycle-NN-<cycle-name>/plan.md`)
- `04` — tasks (`specs/cycle-NN-<cycle-name>/tasks.md`)
- `05` — analyze (cross-phase consistency check)
- `06` — implement (code + updating `tasks.md`)
- `07` — validate (running the tests and checking the DoD)
- `08` — doc-sync (updating `docs-generated/` and the consistency gate)
- `09` — review & merge (according to the `## Review and merge` section: `09` in a single step — or `09a` create-pr → `09b` merge when a PR is submitted)

The folder of every cycle: `specs/cycle-NN-<cycle-name>/`

## Git and branching conventions

- **Version control:** _(git | "NO version control (neither GIT nor anything else), and none is planned." — BD11)_ — if the "NO" flag is written in, phases 00/01 and 02–09 **skip every git step** (no branch, no warning, no commit).
- **Main branch:** `main` — the base the cycle branches are cut from (BD2). _(A project may differ, e.g. `master`; the branch logic reads this field.)_
- **Cycle branch:** every development cycle lives **on its own branch**, cut from `main` (BD1–BD2). The branch contains the `specs/`, `docs/` and `src/` changes alike.
- **Opening the branch:** it is created **in the cycle management phase (01)**, at the very beginning of the cycle (not in 02/06); the 00 project setup itself runs on the `feature/project-setup` branch (BD12).
- **Branch naming strategy (BD8):** `feature/cycle-NN-<name>` _(a template, with placeholders: `cycle-NN` — the identifier of the cycle, `<name>` — the name of the cycle, `<jira>` — the ticket number, if the organisation asks for it, e.g. `feature/<jira>-cycle-NN-<name>`; the framework fills it in when the cycle is opened, and if `<jira>` stands in it, asks for the ticket number; for the branch of the small-change path (`/as-small-change`) `small-change-<slug>` takes the place of `cycle-NN-<name>`)_ — the **folder name** is always without a prefix regardless of this, plainly `cycle-NN-<name>` (BD3).
- **Merge / back-integration:** according to the `## Merge strategy` section (PR or direct merge; if there is no decision/remote, the default is the direct merge — BQ7), after the successful run of 09; the same section also governs the back-integration of the branch of the 00 setup (BD7/BD15).
- **Commit granularity:** one commit per task.
- **Small-change limit:** 3 files / 30 lines _(the size guard of `/as-small-change`: at most this many changed files and added + deleted lines measured against the main branch; no test file may change. Not a required field — without it this is the default.)_

## Merge strategy

_The agent uses this when closing the cycle (phase 09). It has to be clarified in phase 00, and the access has to be **tried out** — `conventions.md` cannot be closed until we successfully reach the chosen provider (or the user chooses an alternative / a local merge)._

_**A single source of truth for back-integration (BD15):** this section states how **any** finished branch gets back into `main` — the cycle branch (09), the 01/00 branch warning (BD6), and the back-integration of the own `feature/project-setup` branch of 00 (BD12) all work from this. If there is no explicit decision or remote, the **default is the direct merge into `main`** (not a PR — BQ7)._

_**The bound fields (`Provider`, `Merge type`):** only one of the listed values stands in the field, a comment goes into a separate line below the field — for example `- **Merge type:** merge commit`, below it the indented `_the cycle branch stays visible in the history_` line. The entry of the phases checks this (`conventions-check.py values`), and stops on a tail standing in the field (`merge commit, so that …`)._

_**The `Provider` comes from the installation** (the `--git-provider` switch of the installer, or its menu): 00 does not ask again, it writes the value of the installation here; another provider needs a reinstall. If the installation did not decide it, 00 asks. The centralized path (`SDD mode: centralized`) needs `GitHub` or `GitLab`._

- **Provider:** GitHub | Bitbucket Cloud | Bitbucket Server | GitLab | Local (no PR)
- **Repository URL:** _(for Bitbucket on-prem, the API endpoint as well)_
- **Authentication:** CLI (`gh` / `glab` / `bb`) | token (env var name) | SSH
- **PR target branch:** _(`master` by default)_
- **Merge type:** squash | merge commit | rebase
- **Branch protection:** _(if any — e.g. CI check, review requirement)_
- **Access test command:** _(example — see below)_

_Access validation per provider (phase 00 runs it, a successful exit/HTTP 200 is required):_
- _GitHub: `gh auth status` + `gh repo view <repo>`_
- _Bitbucket Cloud: `curl -u <user>:<token> https://api.bitbucket.org/2.0/repositories/<ws>/<repo>` → HTTP 200_
- _Bitbucket on-prem: `curl -u <user>:<token> <api-url>/rest/api/1.0/projects/<key>/repos/<repo>` → HTTP 200_
- _GitLab: `glab auth status` + `glab repo view <repo>`_
- _Local: there is no validation_

## Review and merge

_**This section drives the last phase of the cycle (RM8):** is there a PR, where the review and the merge run, may the validation of the PR round be skipped, how the developer is notified, and what the CI calls. **The section name, the field names and the values are English literals** — a machine reads them, so they are language-independent (the same rule as for the `[local]`/`[remote]` labels and the test category identifiers); the explanatory text stays in the project language. **In the bound fields** (`PR submission`, `SDD mode`, `Skip PR validation if unchanged`, `Notification channel`) **only one of the listed values stands** (`n/a` in a field that does not apply, except `SDD mode`), a comment goes into a separate line below the field — the entry of the phases checks this, and stops on a tail standing in the field._

- **PR submission:** yes | no | undecided
- **SDD mode:** isolated | centralized _(from the installation, not a question: the `.ci/` folder at the project root → `centralized`, without it `isolated`; another mode needs a reinstall: `./install.sh … --force --sdd-mode <mode>`)_
- **Skip PR validation if unchanged:** yes | no | undecided
- **Notification channel:** slack | teams | command | none | undecided
- **Notification secret (env var):** AS_NOTIFY_WEBHOOK
- **Notification command:** _(only if the channel is `command`)_
- **CI agent command:** _(optional — an OVERRIDE of the command template of the wired-in CI agent, with a `{prompt}` placeholder)_

_**Which skill runs — `PR submission` decides, not `SDD mode`:**_
- _`no` → a **single** skill: `/as-merge-deploy-test` (09)._
- _`yes` → **two** skills: `/as-create-pr` (09a) → `/as-merge` (09b) — in the PR round `09b` also runs the validation (into the `test-report/pr-validate/` folder)._

_**The validation of the PR round.** On the PR path `as-merge` (09b) — on the centralized path the CI entry point — after bringing in the main branch and bumping the version runs on the cycle branch the same validating skill as the developer on their machine (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`), into the `test-report/pr-validate/` folder: the same tests (the `validate` rows of the machine run table of `plan.md`, in a quick-flow cycle the validation categories of `spec-plan.md`), the same static checks, the same fix loop. The merge may come only after a green result: on the isolated path `as-merge` merges (after a confirmation), on the centralized path the CI takes it as far as the green check, and a human merges the PR at the provider. The CI round is a formal gate: if the cycle branch was in sync with the fresh main branch before the local validation, it finds nothing new._

_**Skip PR validation if unchanged.** With `yes` the PR round skips the validation if the green full round of the local validation is for this same code: the commit of the round already contains the current tip of the main branch, and there has been no code change since (outside the `specs/` and `docs-generated/` folders). The evidence of the skip is `test-report/pr-validate/skipped.md`, and in that case the merge gate reads from the table of the local round. With `no` the validation always runs. There is no PR round without tests: either the full validation runs, or nothing._

_**The cycle is closed by the merge** — on the PR path together with the validation of the PR round. What comes after the merge — dev deploy, a dev test in an integrated environment, release — belongs to the **project's CI/CD**, outside the framework: it has no field in this section._

_**Notification.** The secret lives **exclusively in an environment variable**, only the NAME of the variable goes into the section (the same rule as in the `Authentication: token (env var name)` field of `## Merge strategy`) — a webhook URL passed as a command-line argument would leak into the transcript, into `check-log.md` and into the CI log as well. `none` is a **legitimate, explicit answer** (a one-person PoC), but not one that follows from silence. Email gets no separate backend: the `command` value covers it (`msmtp`, `sendmail`, a company script), just as it covers Jira or PagerDuty._

_**CI agent — it is decided at BUILD TIME, and therefore it has NO field.** On the centralized path the CI calls the `.ci/ci-run-skill.sh <skill> <cycle-path>` adapter; which agent runs behind it is **wired in by the installer** (`./install.sh --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|antigravity|command>`), not read from a field at run time. What is decided at build time does not stay a field (`LG2`/`LG17`): out of a reformatted markdown section the old field parsing would have returned a **silently empty** value — at the most expensive point of the CI. **The agent is also tried out when the project starts** (`.ci/ci-run-skill.sh --selftest`), exactly like the access of the merge provider: a non-interactive run that turns out not to work first on a live PR fails in the worst possible place. **The `antigravity` branch calls the `agy` CLI** (`agy -p`): the selftest also checks its version (at least 1.2.11), its authentication (`GEMINI_API_KEY` or a token file), its model and its permission mode (`--ci-agent-permissions rules|skip`); in `rules` mode the project's own commands (test, build) have to be in the `AS_CI_ALLOWED_COMMANDS` env var on the CI. The `CI agent command` field **stays, as an override**: a changed CI recipe should not require a reinstall._

_**Validity rules** (00 checks them at write time, because a configuration error is cheaper to catch there than at the end of every cycle):_
- _`SDD mode: centralized` + `PR submission: no` → **rejected** (the centralized path is PR-triggered by definition);_
- _with `Notification channel` ≠ `none` the `Notification secret (env var)` is **mandatory**;_
- _with `Notification channel: command` the `Notification command` is **mandatory**;_
- _`SDD mode: centralized` but **no `.ci/` folder** in the project root → **STOP**: the framework was not installed in centralized mode, so the CI has nothing to call. Re-run the installer with `--sdd-mode centralized --ci-agent <name>`. The other way round (`isolated` + an existing `.ci/`) is only a **warning**: the entry point is there, but the process does not use it;_
- _**In a no-VCS project the whole section is `n/a`**: after `08-doc-sync` the `n/a` branch of `as-merge-deploy-test` closes the cycle (version bump, roadmap `✅`, closing message) — `as-create-pr` and `as-merge` do not run, there is no deploy and no merge._

## Versioning

**Version sync command:** — _(the command, `—`, or `undecided`)_

_**The version of the product.** The `VERSION` file in the project root is a single line of semver (`MAJOR.MINOR.PATCH`) — this is the truth. The framework bumps it on the merge branch of the cycle end — on the PR path after bringing in the main branch, on the PR-less path after the main-branch check (`version-bump.py`): a normal cycle → `MINOR` +1 (`PATCH` resets), a bugfix cycle (`cycle-NN.M_bugfix_…`, without a running cycle `cycle-NN_bugfix_…`) → `PATCH` +1, the `**Version step:** major` field of `plan.md` → `MAJOR` +1; the small-change path (`/as-small-change`) does not bump by default, only on explicit request `PATCH` +1, in the same commit. The step **always computes from the `VERSION` of the main branch**. The framework does **not** write a native version file (`pom.xml`, `package.json`, `.csproj`) — if the project has one, the **Version sync command** brings it into sync: a verbatim command, the `{version}` placeholder is replaced by the new version (the `AS_VERSION` environment variable carries it too); `—` = there is no native version file. The command has to run wherever the merge branch runs (on the centralized path on the CI runner too). On a failed sync the bump is restored, and `VP2` and the merge do not run._

_Examples (GNU `sed`):_
- _Maven: `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false`_
- _npm: `npm version {version} --no-git-tag-version --allow-same-version`_
- _.NET: `sed -i 's#<Version>.*</Version>#<Version>{version}</Version>#' src/App/App.csproj`_
- _Gradle: `sed -i 's/^version=.*/version={version}/' gradle.properties`_

## Deploy to the test environment

_**The real deploy is used by the PR-less end of the cycle (`/as-merge-deploy-test`) and — if the `## Deploy-affecting changes` section asks for it — by the full round of the validation too, from the developer's machine; the `### Trial deploy` subsection by both paths** (the full round of the validation locally, in the PR round and in the fix loop of the end of the cycle). The five values of the `Deploy status` field (English literals, not translated): `undecided` — we do not know yet whether there will be a remote deploy; `not-needed — <reason>` — this project has no deploy, the `dev-test` phase is not allowed in the plan either; `needed` — there **will be** a remote deploy and dev test, but how is not worked out yet; `planned` — we know how, but it is not built yet (there is no command in the section yet, only the target environment and the allowed targets, if they can be known, and if known, which cycle builds the deployer); `ready` — the `Build and deploy command`, the `Health-check` and the `Rollback command` are real (only then can it be written), the end of the cycle deploys and runs the dev test. Next to `undecided`, `needed` and `planned` the end of the cycle merges without a deploy and a dev test, stating it, with the command to fill it in (`/as-project-setup deploy`); the section is filled in to `ready` by the cycle that builds the deployer, and the spec writing warns about the unfinished state in every cycle. The field is mandatory: its absence is an error, the framework does not infer it. The framework reads the section from one place (`run-tests.py --deploy-state`). On the PR path the end of the cycle has no deploy step: whatever comes after the merge belongs to the project's CI/CD (the dev deploy of the validation runs by the route of `## Deploy-affecting changes`)._

**Deploy status:** `undecided` _(`undecided` · `not-needed — <reason>` · `needed` · `planned` · `ready`)_

### Where

**Target environment:** — _(cluster, namespace / place, address)_
**Allowed targets:** — _(only these may be touched; the "no other environment may be touched" limit goes here)_

### Prerequisites

**Access:** — _(how you log in to the target)_
**Prerequisite check:** — _(a command and its expected result, e.g. the login and the namespace)_
**Required tools:** —
**Required secrets:** — _(only the NAMES of the variables, their values live in the `.alespec-secrets/` folder)_
**Network:** — _(VPN, proxy)_

### Build

**Build and deploy command:** —
**Package tag:** —
**Package registry:** — _(where the target environment downloads the package from, and whether the command uploads it there)_
**package-smoke:** — _(the `package-smoke` row of the test plan starts the package with the configuration of the target environment; an exception only stated: `none — <who, when, why>`)_

### Deploy verification

**Health check:** — _(the command and the **expected result**)_
**Running version query:** — _(and that it must match `VERSION`)_
**Rollout timeout:** —

### Rollback

**Rollback command:** —
**When to use:** — _(e.g. after a failed health check or a failed dev test)_
**Failure diagnostics:** — _(command(s) that save the cause of the failure BEFORE the rollback — e.g. the log of the running instance and the events of the target environment)_

### Trial deploy

**Trial deploy status:** `undecided` _(`undecided` · `not-needed — <reason>` · `needed` · `planned` · `ready`)_
**Trial deploy mode:** — _(`sandbox` · `local-cluster`; only next to `planned` and `ready`, next to the other states `—`)_

_**The fields (all verbatim values that the skill executes).** **Target environment:** the name and the address (e.g. `dev — https://dev.example.com`). **Build and deploy command:** producing and installing the package; the `{version}` placeholder is replaced by the bumped `VERSION`. **Package tag:** the tag of the package / image — the bumped `VERSION`, e.g. `registry.example.com/app:{version}`. **Health check:** a command against the target host that exits with zero when the system is ready for the test. **Rollout timeout:** how long the skill waits for a green health check before it takes the deploy as failed (e.g. `5m`). **Rollback command:** puts the test environment back on the previous version — **without it the deploy does not start**, because a failed dev test would leave the environment on a faulty version. **Running version query:** optional; if present, the skill compares the running version with `VERSION` and the tag. **Package registry:** if the `Package tag` names a registry (a registry address, an artifact store), it is **mandatory** — the target environment downloads the package from there, so the `Build and deploy command` has to include the upload as well, or the field states that the upload happens another way (`--deploy-state` treats its absence as an error). **package-smoke:** next to a `ready` deploy the `package-smoke` row of the test plan (`Phase: validate`) starts the built package with the configuration of the deployment template and waits for the health check, still before the deploy at the end of the cycle; so the category goes into the `Test categories` dictionary too. Its absence is allowed only with a stated exception: `none — <who, when, why>` (without a reason it is an error) — otherwise the entry of the validation stops. **Failure diagnostics:** the failure branch of the end of the cycle runs it **before** the rollback, and saves its output into `test-report/dev-test/diagnostics.log`; if it is empty, the failure description states that the cause cannot be traced after the rollback. **The trace of the last successful deploy does not go here:** the framework writes it into the `DEPLOY_LAST_SUCCESS` line of `.alespec-env/deploy.env` (the trial deploy and every successful deploy at the end of the cycle); this section is a rule edited by people, it keeps no state. **The other new fields** (`Allowed targets`, `Access`, `Prerequisite check`, `Required tools`, `Required secrets`, `Network`, `When to use`, `Failure diagnostics`) **are optional**; the names and the shape of the fields stay the old ones (`**Field:** value`) next to the grouping, so a flat, old section works unchanged. If the `Prerequisite check` is filled in, the skill runs it BEFORE the deploy confirmation; the expected result of the `Health check` is compared with the output._

_**The trial deploy** (`### Trial deploy`): if a cycle affects the deployment (its plan states it, or its change falls on the conditions of `## Deploy-affecting changes`), the full round of the validation deploys the code of the cycle into a **trial target** and smoke-tests it there — it does not touch the running instance of the shared development environment. The **status** of the trial deploy is the same five literals as that of the dev deploy — the two may differ —, its **mode** is a separate field: `sandbox` (the developer machine reaches a sandbox of the development environment) or `local-cluster` (a single-machine cluster running on the developer machine). Only the `ready` state is a trial target, with a filled-in mode and hook; next to `not-needed — <reason>` (neither is available) `package-smoke` runs with a deployment-like configuration; `undecided`, `needed` and `planned` go the same way, but the validation states the skip and gives the command to fill it in. The trial deploy is done by the project's own hook: `.alespec-hooks/sandbox.sh up|smoke|diag|down` — it produces the trial set at run time from the final deployment set (the cycle name, a sandbox suffix and the version in the names), so there is no second set. The two status fields are always mandatory; next to a `ready` dev deploy or a `ready` trial deploy at least one `files` row in the table of `## Deploy-affecting changes` too; for a `ready` trial deploy the hook is filled in (`--deploy-state` treats a skeleton hook as an error)._

_The deploy runs BEFORE the merge, from the merged and version-bumped branch of the cycle, every time **after an explicit confirmation**. The tests of the dev test come from the rows of the machine table of `plan.md` with the `dev-test` value (the `dev-test` value of the `Report phases` field demands their reports — only those rows of the `## Test reporting` table whose run category ran in the dev test)._

## Deploy-affecting changes

_**When a cycle affects the deployment** — the framework's single source for this (the gate of the plan, the trial deploy and the dev deploy of the validation all decide from it). One condition per row: **`files`** — a glob pattern relative to the repository root (`deploy/**`, `helm/**`, `Dockerfile*`, `src/main/resources/application*.yml`); matched against the files of the planned changes of the plan and, at the entry of the validation, against the diff of the cycle (since the main branch). **`config`** — the rows of the configuration table of the plan: `any` (any new or changed parameter), `env` (the `Where it comes from` cell names an environment variable — the word `env` or an all-caps name with `_`), `deploy-source` (the `Dev deploy` cell names a source supplied at deploy time). A `config` condition is measured only by the plan; in the quick flow, which has no configuration table, only the `files` rows decide. An empty row, an unknown kind or `config` value in the table is an error (`conventions-check.py values`)._

| Kind | Pattern | Why |
|---|---|---|
| `config` | `deploy-source` | a parameter supplied at deploy time (the `Dev deploy` cell of the configuration table of the plan) |

**Dev deploy during validation:** `undecided` _(`undecided` · `no — <reason>` · `yes`)_
**Dev deploy route:** — _(`all` · `no-pr`; only next to `yes`, otherwise `—`)_

_**The two fields.** **Dev deploy during validation:** if a condition holds, the full round of the validation (`/as-validate`, `/as-validate-quick-flow`) also deploys the code of the cycle **onto the shared dev environment** after the trial deploy (with the commands of `## Deploy to the test environment`, with the cycle tag as the version), and runs the health check and the dev test — `yes`; `no — <reason>`: no, the dev deploy runs only at the end of the cycle; `undecided`: not decided yet — the validation states the skip and gives the command to fill it in (`/as-project-setup deploy`). The step asks for confirmation once at the start of the run; on failure the fix loop may deploy again, the `Rollback command` runs only when the loop stops. The dev deploy starts only next to `Deploy status: ready`. **Dev deploy route:** on which end-of-cycle path the dev deploy of the validation runs — `all`: on the PR path and on the PR-less path too, `no-pr`: only without a PR (`PR submission: no`). The dev deploy always runs on the developer's machine, in the local validation; the PR round (`pr-validate`) does not deploy onto the dev environment. Next to the `ready` state of `## Deploy to the test environment` or a `ready` trial deploy the table needs at least one `files` row._

## HTTPS and certificates

**HTTPS everywhere:** yes _(`yes` · `no — <reason>` · `undecided`)_
**Local certificates:** `local-tls.py` _(or the project's own tool — `<tool> — <reason>`)_

_**In an enterprise environment certificate handling is one of the most frequent deployment errors** — so here every component runs on HTTPS: the developed application, every mock and every helper component, locally and in the tests too. The certificate questions (where the trusted CA comes from, whether the verification can be turned on or off, hostname verification, a client certificate, expiry, the source at deploy time) are questions of the spec and the plan; the plan lists every HTTPS connection in the `TLS connections` table, and plans a positive and a negative test for each. The local certificates are produced by `local-tls.py` into the gitignored `.alespec-tls/` folder (a new CA per run; `--negative`: expired, not yet valid, wrong host name, issued by a foreign CA). A component that cannot do HTTPS goes onto the `HTTP exceptions` list of the plan, with a reason; every other `http://` address in the plan and in the machine table is `Must fix`._

## Ale-spec issue reporting

**Issue target:** `alespec-repo` _(`alespec-repo` · `jira` · `command` · `local` · `undecided`)_
**Project code:** — _(a short, unique identifier, e.g. `PRJ-42` — mandatory for every target; not a customer or application name: it goes out in the title of the report)_
**Customer terms:** — _(with commas: the customer and application names, domains, cluster and environment names that may not stand in an outgoing report; if there are none: `none — <reason>`; mandatory except for the `local` target)_

_When the framework gets stuck in the project (it stops, its fix loop runs out, a manual workaround is needed) or behaves wrongly, `/as-report-alespec-issue` writes an analysis into the `.alespec-issues/` folder, and after approval forwards it here: `alespec-repo` — an issue in the target repo (its address in the `ALESPEC_ISSUE_REPO` line of `.alespec-env/alespec-issue.env`, its token in the `ALESPEC_ISSUE_GITHUB_TOKEN` line of `.alespec-secrets/alespec-issue.env`; without a token the logged-in `gh` sends it; the project code in the title, with labels); `jira` — the `Jira project`, `Jira URL` and `Jira token (env var)` fields are needed (the token in `.alespec-secrets/`); `command` — the `Issue command` field, with the `{file}` and `{title}` placeholders; `local` — no forwarding. Before sending, the command writes a sendable version (the names and paths of the project with placeholders), reviews it by machine (the sensitive items and the `Customer terms`) and with a fresh-eyed agent, shows the title, the start of the body and the findings, and asks for approval — the report goes out, no customer data may be in it._

## Test structure

```
test/
  unit/          — isolated function tests, every dependency mocked, fast
  integration/   — component-level tests, external HTTP/service boundaries mocked
  e2e/           — the whole system runs, with real or realistic mock services
  performance/   — load and stress tests, separate tooling
  mocks/         — reusable mock servers, test doubles, fixtures
  helpers/       — helper functions shared between tests, report generators
```

### Testing principles

- A unit test is mandatory for new business logic.
- An integration test is mandatory for a new API endpoint or service integration.
- An e2e test is mandatory for a new complete process (at user story level).
- Mock servers go into the `test/mocks/` folder, in a reusable form.
- Every test suite can be run on its own and is stateless after cleanup.

## Test framework

_The following are **recommended defaults** with modern, up-to-date tools (for local developer use). They are not mandatory: in phase 00 the agent asks about them explicitly in one round — "The suggested test stack: <default>. Is it suitable, or would you like something else (e.g. Cypress, Jest, Vitest, go test)?" — and records the developer's decision. From then on this section is the single source of truth: phases 03/07 reference it, they do not repeat the tool name._

- **Frontend E2E:** Playwright _(recommended — alternative: Cypress)_
- **Backend tests:** Python — `pytest` + `httpx` _(recommended — alternative: the native framework of the project's language, e.g. Jest/Vitest for Node, go test for Go)_
  - Location of the test files: `test/` (in the subfolder matching the test structure of the project) — _information for a human; the per-category globs of the **machine discovery** are given by the `### Test file locations` table of the `## Test execution` section (RP1: do not duplicate a value here)_
  - Python test dependencies: `requirements-test.txt` or the `pyproject.toml [test]` section
- **E2E infrastructure:** `docker compose` — a containerized full stack
  - E2E compose file: `docker-compose.e2e.yml` in the root of the project
- **Mock tools:** _to be filled in per project — which mock frameworks, servers and stub tools we use_

## Test reporting

_**Mandatory section (TR3).** The **own, openable report** of the project's test tool (Allure HTML, Playwright HTML, pytest-html, JUnit XML, coverage report, etc.) must get into the `specs/cycle-NN-<name>/test-report/` folder of every cycle — after a `/clear` the chat is gone, and the report is the only evidence that can be checked afterwards. `07-validate` enforces this table with a **deterministic gate** (`report-gate-check.py`): a missing artifact → the validation cannot be closed as PASS. The column order is fixed. **The second column (`Run categories`) binds the row to the run:** in a round folder the gate asks only for the artifacts of the rows whose category ran in that round (by the `results.json` of the round) — so a narrow round (for example the dev test with a single remote category) does not ask for a report it could not even produce. Copying the report of another round or phase over is not allowed: the gate rejects a byte-identical HTML report (`COPY`)._

_**Where they go (TR5):** the reports do not go directly into the root of `test-report/`, but into **per-round subfolders** — `test-report/validate/round-01/`, `round-02/`, … for the validation rounds (the review is step 2 of the round of 07, it does not get a separate folder). This way every round of a self-healing loop keeps its own evidence, and the report belonging to a failure marked in the step table of `validation-report.md` can be opened. **The last column of the table is a path relative to the ROUND FOLDER** (a file or a folder) — the round folder is handed to the `as-test-runner` and to the gate by the calling phase (`--report-subdir`)._

**Report generation required:** yes
**Artifact path base:** round-folder
**Report phases:** validate

_**Report phases (TR6).** The field lists WHICH phases are required to give reports — each of them the artifacts of the rows of the categories that ran in its round (not the whole table): `validate` (the full rounds of 07 — this is the default; the PR round, `test-report/pr-validate/`, runs with this obligation too) and `implement` (the closing state of 06) and `dev-test` (the dev test of the PR-less end of the cycle after the deploy, `test-report/dev-test/` — only next to a filled `## Deploy to the test environment` section) — as a comma-separated list (`implement, validate`). If `implement` is also listed, 06-implement generates the reports of its `implement`-phase categories into the `test-report/implement/` phase folder before the status change, and the same `report-gate-check.py` closes it. If not, 06 only writes `check-log.md`, and the evidence comes from the first FULL round of 07. The behavior of an old project without the field is unchanged (`validate`). **When is `implement` worth it?** If the implementation run has evidence value of its own (browser screenshots, REST audit logs, long E2E runs) that the round of 07 no longer reproduces in the same state._

_**The marker is mandatory (TR5/b).** The meaning of the last column changed on 2026-08-07 (`test-report/` root → **round folder**), but its format did not — an old table would therefore be silently misinterpreted. In the absence of the marker, `report-gate-check.py` **does not guess**: `exit 2` + the line to be added. Accepted values: `round-folder` (today's scheme) or `test-report` (the old, flat scheme — in which case the gate resolves the paths to the root of `test-report/`). Migration of an existing project: write in the marker with the real scheme, and if the cycle is switching to today's scheme now, rewriting `conventions.md` is **part of the cycle** (see the "The gate configuration moves together" rule of 03)._

_**The boundary towards `specs/test-conventions.md` (TC1/c):** the **report artifacts, their path base and the report-generating commands** belong here, into `conventions.md` — this is what the TR3 gate reads. The **test recipes and coordinates** (how the stack starts, which call, which test user) belong into `specs/test-conventions.md`, which 08-doc-sync maintains. The report layout or a report command changes → **`conventions.md`**; "how it runs / what it needs" changes → **`test-conventions.md`**; if both → **both**. Mixing the two up is the most frequent source of the gate of 07 looking in the old place._

| Test category | Run categories | Tool | Report-generating command | Artifact in the round folder |
|---|---|---|---|---|
| E2E | ui, rest-e2e | Playwright (+ Allure) | `npx playwright test --reporter=html && npx allure generate ./allure-results --single-file -o ./allure-report` | `allure-report.html` |
| Unit / integration | unit | _the chosen runner_ | `<report-generating command>` | `unit-report.html` |
| Coverage | unit | _e.g. c8 / coverage.py_ | `<command>` | `coverage/` |
| Application-side audit / REST request-response | rest-e2e | _the service's own log writing_ | _a by-product of the test run — the command is turning the logging on_ | `e2e/rest-logs/` |

_Rules for filling it in:_
- **Prefer a single-file HTML** (`allure generate --single-file`, `--reporter=html` into one file), because the report goes into the git diff of the cycle. If the tool can only produce a folder (e.g. a full Allure static site), that is acceptable too — then the folder name should end with `/` (`allure-report/`).
- If there is no report artifact for a category, `-` goes into the last column (the gate skips that row).
- **In a cell the `|` sign is written as `\|`** (in a command: `… \|\| cp -r …`) — an unescaped `|` is a cell boundary, and the gate flags the row with `exit 2`. The five columns of the table and its header are fixed: the gate identifies the columns from the header, and does not read a table of another form (for example one extended with a `Phase` column).
- **The `Run categories` column** holds those ids of the `## Test execution` vocabulary whose **run produces** the artifact of the row (comma-separated; `*` = the run of any category asks for it): for the unit report `unit`, for the coverage the category that gives the coverage, for the E2E / Allure report the `ui` and the `rest-e2e*` categories, for the REST audit log the **local** `rest-e2e` categories (a test running against a remote instance writes no such log). The cell cannot be empty — the gate stops an old table without the column with `exit 2` and the `/as-project-setup update` command.
- **🔴 The REST logs go into PER-TEST subfolders:** `<artifact>/<local|remote>/<test-name>/`. The `local`/`remote` level is **language-independent**, and follows from the **test's own marking** (not from the address called — a `127.0.0.1` behind an `oc port-forward` is **remote**, while a compose service name is **local**). The test name is the name of the test function, normalized to be path-safe: **every `[^A-Za-z0-9._-]` character to `-`, leading and trailing `-` trimmed, NO lowercasing** (`test_foo[dev01]` → `test_foo-dev01`; the parameter does **not** become a separate subfolder). The gate of `07` (`RL1`/`RL2`) joins on this structure: it checks whether the logs under `remote/` really contain a non-local address, and whether every scenario marked `[remote]` produced a log at all. Without it the log is **one flat heap** from which it cannot be established afterwards which test called what — and a folder full of files inherited from an earlier round **looks full**. _(The artifact cell of the TR3 table does NOT change — it stays `e2e/rest-logs/`; the new levels go BELOW it, and `report-gate-check.py` walks the folder with `rglob`, so it sees the nested structure without any change.)_
- **Application-side evidence is a TABLE ROW too, not free text.** Whatever is produced during the test run and can be opened afterwards — a REST request/response audit log, a correlation-id trace, an application log excerpt — put it into the table just like the report of the test tool. What the table does not ask for, `report-gate-check.py` **does not look for**: it is silently omitted, and its absence only surfaces months later. The file name and header convention is recorded in `specs/test-conventions.md` (TC1/c), but **whether it is mandatory** belongs here.
- **If the project does not generate a test report at all**, set the flag above to `no`, **with a justification** (e.g. "there is only a manual smoke test"). This is a conscious, recorded decision — the gate is then skipped. Leaving it empty or leaving an unfilled table is **not** an option: the gate then reports a usage error.

_**Test management (e.g. TestDino) — OUTSIDE the framework.** The framework does not upload test results to an external provider: the only evidence of a cycle is the committed `test-report/` set. If the project uses a test manager, it runs in the **project's CI**, outside the cycle — the reporter block, the token and the upload are the project's job, and this section has no field for them._

## Test execution

_**Mandatory section (KT1).** This section is the single machine-readable source of truth for **out-of-cycle** test execution: the `/as-run-tests` helper command reads from it which category to run with which command, and the test inventory of `08-doc-sync` (`docs-generated/test-description.md`) discovers from it which test files exist. **Cycle**-level execution is still given by the machine-readable run table of `plan.md` (TP4) — the two do not replace each other: this section is project-level and cycle-independent, while that one is about one round of one cycle._

**Test categories:** unit, rest-e2e, ui

_The category dictionary of the project, listed with commas (recommended baseline: `unit` · `rest-e2e` · `ui`, optionally `coverage`; next to a `ready` deploy `package-smoke`). The `Category` values of the machine-readable run table of `plan.md` must be **subsets** of this set — this is checked by the mechanical gate of `05-analyze` (KT2). The category identifiers are **language-independent** (they join onto paths and gates: `test-runs/<category>/…`), so do not translate them._

### Project-level run table

_The column schema is **identical** to the machine-readable run table of `plan.md` (TP4/b) — one parser, one rule. `run-tests.py` reads with FIXED column positions, so the first column is always `Category`, and the order cannot be swapped. The values of the `Type` column (`gyors` / `nehez`) are the language-independent values of the script's `--type` flag — they are not translated._

| Category | Type | Prerequisite | Command | Result file | Format | Cleanup | Environment | Phase | Preparation |
|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `<verbatim command, with a machine-readable reporter>` | `junit.xml` | junit | — | local | — | — |
| rest-e2e | nehez | `<the reachability probe of the target>` | `<command with the target host>` | `<file>` | junit | `<teardown>` | `<remote — the name of the target environment>` | — |

_Filling rules:_
- **The `Phase` column is `—` here:** this is an **explicit marker** ("not phase-bound"), not an empty cell and not a silent default — an out-of-cycle run has no phase. `/as-run-tests` calls the script without a phase filter, so that branch of the filter does not even run. **In the machine table of `plan.md` an empty cell is an ERROR though** (PH1): there every row carries an explicit, comma-separated list (`implement`, `validate`).
- **The `{round}` and `{phase}` placeholders work here too:** `/as-run-tests` passes the `test-runs/…` run folder as `--round-dir`, so `{round}` resolves to that — not to a cycle folder.
- **The EV rules apply:** the command of a `remote` environment row contains the target host **literally** (EV3), and there is a `Prerequisite` probe to the same target for it (EV4); `localhost` / `127.0.0.1` without a declared port-forward is **FORBIDDEN** (EV5). `run-tests.py` measures this at runtime as well (`exit 4`).

### Test file locations

_The globs of the **machine discovery**, per category. This is the single input of `test-inventory-check.py` (LD5), and this is the **only regulated place** where the scope of the test inventory can be narrowed: what is not declared here is not looked for by the inventory gate either._

| Category | Glob |
|---|---|
| unit | `test/unit/**/test_*.py` |
| rest-e2e | `test/e2e/**/*.spec.ts` |
| ui | `test/ui/**/*.spec.ts` |

_The text "Location of the test files" line of the `## Test framework` section speaks to a **human** and stays — but it does not duplicate a value: the machine-read globs live **only here** (RP1: one concept, one place). If a category has no test file, `—` goes into the `Glob` cell; the category still stays part of the dictionary._

## Naming conventions

- **Files:** `kebab-case`
- **TypeScript classes:** `PascalCase`
- **Functions, variables:** `camelCase`
- **Environment variables:** `UPPER_SNAKE_CASE`
- **Unit test files (TypeScript):** `<module>.test.ts`
- **Unit test files (Python):** `test_<module>.py`
- **E2E scripts:** `cycle-NN-<description>.sh`

## Ports and services

_The ports of the application's components. For example:_

| Component | Port |
|-----------|------|
|           |      |

## Environment variables

_Secrets live in the `.alespec-secrets/` folder at the project root (`NAME=value` lines, gitignored; `.alespec-secrets/README.md` describes it). List only the **names** of the mandatory variables here, with a one-sentence description — never a value._

## Sonar quality check

_(The section cannot be left out: the Sonar interview of `00` fills it in, and its closing gate (`sonar_common.py check`) looks at it. **Two fields, two places:** `Sonar mode in cycle` belongs to the analysis on the developer's machine (the cycle and the PR round run on the machine), `Sonar mode in CI` to the PR round in the central CI. The section holds the **decisions** (the mode and its reason, the thresholds, where the scanner settings live); the **data** (host, port, scheme, project key, the name of the local container and volume) is in the tracked `.alespec-env/sonar.env` — the scripts read it from there, not from this text —, the token in the gitignored `.alespec-secrets/`. Without Sonar the project runs only on the user's explicit instruction: `none — <who said it and when>`.)_

- **Sonar mode in cycle:** `local` _(on the developer's machine; one of three values, mandatory: `local` = **the framework manages** the server — one own container per project, labelled `ale-spec.managed=local`, with a persistent named volume, only on the local interface (`127.0.0.1:<port>`), without a token; the framework starts it before the `sonar` step of the validation (creates it if there is none), and stops it at the end of the validation · `remote` = every server **not managed by the framework** — the central server, and a pre-configured, tokened container running permanently on the developer's machine too; its mandatory data is in `.alespec-env/` (`SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`) and the token in `.alespec-secrets/` · `none — <the user's instruction, date>` = the Sonar layer is left out — only on explicit instruction, and this is visible in the report)_
- **Where the data lives:** `.alespec-env/sonar.env` (`SONAR_MODE`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`, `SONAR_PROJECT_KEY`, in `local` mode `SONAR_CONTAINER`, `SONAR_VOLUME`) — that of the `local` mode is written by `sonar_common.py init-local --project-key <key>` (it picks a free port from the 9100–9399 range). The order: environment variable → `.alespec-secrets/` → `.alespec-env/`.
- **Project key and address:** the command of the `sonar` row holds the `{sonar_key}` and `{sonar_url}` placeholders — `static-checks.py` fills them in by the mode of the run, and `sonar-gate.py` forms the address and the key from the same rule. On the developer's machine (in both cycle modes) the key is separate per cycle: `<project-key>-cycle-NN`, the address in `local` mode `http://127.0.0.1:<SONAR_PORT>`, in `remote` mode the address of `.alespec-env/`; a `Sonar mode in CI: remote` run does a **PR analysis** with the address and the **constant** key of the CI environment (`SONAR_PROJECT_KEY`, without a suffix). Closing the cycle deletes the key of the cycle on the framework's container (`local`).
- **Measuring "new code" in `local` mode:** before the first analysis of the cycle a base scan runs on the starting state of the cycle (the common point with the main branch, in a standalone local clone), and every scan runs with `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion` — `static-checks.py` adds all three to the `sonar` row, they need not be written into the project's command. This way "new code" is exactly the change of the cycle; the storage is persistent, so the base scan runs once per cycle.
- **Running the scanner:** the command goes into the `sonar` row of the `## Static and security checks` list, verbatim — for example:
  - TypeScript/JavaScript: `podman run --rm --network=host -v ".:/usr/src" -e SONAR_TOKEN docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` _(on an SELinux machine the volume should be `":/usr/src:z"`; the `local` container runs without a token, a `remote` server reads the `SONAR_TOKEN` variable — the value of the token never goes into the command)_
  - Java (Maven): `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` _(in `remote` mode the token: `-Dsonar.token=$SONAR_TOKEN`)_
  - _the address and the key are always placeholders — a written-in address (`-Dsonar.host.url=http://127.0.0.1:…`) would analyse to the wrong server in the central CI, so the run stops there; `static-checks.py` adds the organization (`-Dsonar.organization`) and the flags of the PR analysis itself_
  - _(further languages: fill in the scanner command adapted to the structure of the project)_
- **Sonar mode in CI:** `n/a` _(the PR round in the central CI; only with `SDD mode: centralized`, mandatory there: `remote` = a remote server (SonarCloud or a company SonarQube) — **all its data lives on the CI platform, not in the repository**: the `SONAR_HOST_URL`, `SONAR_PROJECT_KEY` and (if the server asks for it) `SONAR_ORGANIZATION` variables, the `SONAR_TOKEN` secret; `.alespec-env/` does not count here, the key is constant, the analysis is a PR analysis · `local` = the CI starts the framework's container on the runner (podman or docker-in-docker and network are needed; on the fresh container the base scan runs in every run) · `none` = Sonar is left out in the PR round · `undecided`; in every other case `n/a`. The two fields are independent: `remote` is possible next to `Sonar mode in cycle: local` too)_
- **Scanner settings location:** _(where the project-specific scanner settings live — `build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, or the flags of the scanner command —, naming the file)_
- **Special settings:** _(exclusions, **the path of the coverage report** — without it the `new_coverage` condition of the default Quality Gate sees `0.0`, and fails in a real cycle —, Quality Gate / profile, language settings — each naming the source file; or `none`)_
- **Token:** only in `remote` mode; the name of the variable is `SONAR_TOKEN` _(NEVER write the token here, nor into `.alespec-env/` — on the developer's machine its value goes into the `.alespec-secrets/` folder or the environment, in the central CI among the secrets of the CI platform)_
- **Quality Gate expectation:** PASSED — it blocks in the `07-validate` phase until fulfilled. The gate is evaluated by `sonar-gate.py` from the API (QG status + failed conditions + BLOCKER/CRITICAL/MAJOR findings), not by reading the report with an LLM
- **Where the Sonar report lives:** the folder of the validation round — `specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/sonar-report.md` (+ `.html`); generated automatically during the validation, separately per round (TR5). **The Sonar report is produced only by `sonar-gate.py`** (`--out`): no Sonar report generator of your own goes into the report table, and no Sonar command goes into the machine test-run table either

## Static and security checks

_The static step of the validation runs from this list — on the developer's machine and in the PR round as well from this same one; the pipeline only provides the environment (the runner image, the network, the secrets in env vars), not the command. One check per row, the command **verbatim**. The `Failure` column: `exit code ≠ 0`, or in the row of the Sonar analysis the thresholds of `sonar-gate.py` — this row only starts the analysis, the verdict is given by `sonar-gate.py`. In the command the `{round}` placeholder is the folder of the validation round (it may write a report there). The third form of `Failure` is the SARIF threshold: `sarif: <file> ≥ <severity>` (`low` · `medium` · `high` · `critical`) — a finding above the threshold is a failed item of the round one by one, one below goes into the report only. The `Phase` column (`implement`, `validate`, a comma-separated list) says who runs it: an `implement` row is run by `06` at the end of the phase (only a quick check without a server: lint, type check, a quick secret scanner), a `validate` row by the validation; the `sonar` row and the heavy scanners are `validate` only. If the project has no such check, leave the table empty — that is an explicit answer._

| Check | Command | Failure | Phase |
|---|---|---|---|
| sonar | `<the Sonar scanner command, according to the Sonar section above>` | the thresholds of `sonar-gate.py` | validate |
| lint | `<the lint command>` | exit code ≠ 0 | implement, validate |
| dependencies | `<the dependency scanner command, e.g. npm audit --audit-level=high>` | exit code ≠ 0 | validate |
| semgrep | `<e.g. podman run --rm -v "$PWD:/src" docker.io/semgrep/semgrep semgrep scan --config auto --sarif -o /src/{round}/semgrep.sarif>` | `sarif: {round}/semgrep.sarif ≥ high` | validate |

## Risks and known limitations

_Project-level technical limitations, accepted POC boundaries._

<!-- ANCHOR:BD11-vcs-kerdes -->
*"Is there version control (git) in the project? If not, are you planning to introduce it?"*

<!-- ANCHOR:BD11-nincs-vcs-flag -->
"NO version control (neither GIT nor anything else), and none is planned."

<!-- ANCHOR:statikus-ellenorzes-kerdes -->
*"Which static and security checks should run in every validation (the same ones on the developer's machine and in the PR round)? For example the Sonar analysis, lint, type check, dependency and secret scanner — for each I ask for the **verbatim command**, and what counts as a failure. If there is none, say so: then the list stays empty."*

<!-- ANCHOR:sonar-interju -->
*"I ask about Sonar one at a time: (1) **Who manages the Sonar server?** If there is a **central server**, or your machine permanently runs a tokened Sonar of your own, that is `remote`: I need its address (host, port, `http` / `https`) and the name of the env variable of the token — you put the value of the token into `.alespec-secrets/`, you do not tell it to me. If there is no such server, **the framework manages it** (`local`): the project gets its own labelled container, with persistent storage, reachable only from your machine, without a token — the validation starts and stops it. If you explicitly ask for a permanent, tokened local Sonar that the framework does not start, I create it now, and we record it as `remote`. (2) Where do the **scanner settings** live (`build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, or the flags of the scanner command)? (3) Is there a **special setting** — an exclusion, the path of the coverage report (without it the coverage condition of new code fails), a Quality Gate / profile, a language setting?"*

_In `local` mode, after the answer: `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py init-local --project-key <key>` (a free port, `.alespec-env/sonar.env`), then `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py ensure-local conventions.md` as a trial (`stop-local` at the end). If an **unlabelled** Sonar container already stands on the machine (for example an old, hand-started `sonarqube`), the framework never starts, stops or deletes it — at most you offer to use it as `remote`, with a token. If the **labelled** container of the project requires authentication, it cannot be used in `local` mode: ask whether you may delete it (with its volume), or whether it should be `remote`. If the chosen port is busy, `init-local` picks another. **The old layout** (`Sonar mode: central`, the Sonar address in `conventions.md`, the old `secrets/` folder) is walked over here too: `central` → `remote`, the data into `.alespec-env/sonar.env`, the secret files into `.alespec-secrets/` — you do not read the content of the secrets._

<!-- ANCHOR:biztonsagi-szkenner-kerdes -->
*"Besides Sonar, should a further security check run? Based on the stack of the project I recommend these (all optional, the command preferably from a container, so nothing has to be installed): <a list fitting the stack — dependency vulnerabilities: `npm audit` / OWASP Dependency-Check / `trivy fs` · SAST: `semgrep` · secret scanner: `gitleaks` · container image: `trivy image`>. For the one you ask for I also ask the failure threshold (for SARIF the severity: `high`, `critical` …)."*

<!-- ANCHOR:sonar-ci-kerdes -->
*"The PR round runs in the central CI. Which Sonar should run there? (a) **`remote`** — a remote server (SonarCloud or a company SonarQube): you set its address, project key and token **on the CI platform**, not in the repository; the CI analyses the PR, the analysis of the main branch stays untouched. (b) **`local`** — the CI starts the framework's Sonar container on the runner (podman or docker-in-docker and network are needed; on the fresh container the base scan runs in every run). (c) **`none`** — Sonar is left out in the PR round. My recommendation: <if there is a remote server — the `remote` of the cycle field, or a SonarCloud project —, `remote`; if there is none and the cycle field is `local`, `local`; otherwise `none`>."*

<!-- ANCHOR:sonar-ci-remote-teendo -->
_With a `remote` answer the to-do on the CI platform (you do not ask for the token, do not write it and do not read it). On GitHub: *Settings → Secrets and variables → Actions* — on the **Variables** tab `SONAR_HOST_URL` (for example `https://sonarcloud.io`), `SONAR_PROJECT_KEY` and, if the server asks for it (SonarCloud), `SONAR_ORGANIZATION`; on the **Secrets** tab `SONAR_TOKEN`. These four lines go into the `env:` block of the workflow job (the sample pipeline already holds them):_

```yaml
      SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
      SONAR_PROJECT_KEY: ${{ vars.SONAR_PROJECT_KEY }}
      SONAR_ORGANIZATION: ${{ vars.SONAR_ORGANIZATION }}
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

_On a SonarCloud project the automatic analysis must be switched off (it cannot run next to an analysis from CI). The CI entry point reports a missing variable with its name and place before the expensive agent run._

<!-- ANCHOR:teszt-stack-kerdes -->
*"The suggested test stack: <default>. Is it suitable, or would you like something else?"*

<!-- ANCHOR:TR3-riport-kerdes -->
*"What report does your test tool generate, and with which command? (e.g. Allure HTML, Playwright HTML report, pytest-html, JUnit XML, coverage) — this gets into the `specs/cycle-NN-<name>/test-report/` folder in every cycle — into per-round subfolders —, and the validation checks its presence with a deterministic gate."*

<!-- ANCHOR:KT1-futtatas-kerdes -->
*"Which test categories does the project's test suite break down into (e.g. `unit`, `rest-e2e`, `ui`, `coverage`), with which **verbatim command** do I run each category over the whole project, and where are the test files of the category (glob)? This is used by out-of-cycle execution (`/as-run-tests`) and by the discovery of the test inventory — cycle-level execution is still given by the table of `plan.md`."*

<!-- ANCHOR:KT7-gitignore-felajanlas -->
> *"The `test-runs/` folder is currently not excluded from version control. The out-of-cycle test runs of `/as-run-tests` write here: machine-dependent results, regenerable at any time, which do not count in the evidence logic of the framework anyway. I recommend adding the `test-runs/` entry into `.gitignore`. Should I add it?"*

<!-- ANCHOR:BD9-api-guideline-kerdes -->
*"Is there an API design guideline / API policy to follow (REST conventions, versioning, error format, naming)? If yes, where is its document?"*

<!-- ANCHOR:RM8-review-merge-kerdes -->
*"How does a cycle close in this project? **Is there a PR submission**, or does the cycle branch go back into the main branch directly, on your machine? This decides whether a single skill runs at the end of the cycle (`/as-merge-deploy-test`) or two (`/as-create-pr` → `/as-merge`)."*

<!-- ANCHOR:architektura-kerdes -->
*"Does the project prescribe an **architecture**? If so: what **layers** (or components) are there, what does each contain, and which one **may call** which — and is there a prescribed **processing model** (for example non-blocking, event-driven) together with its prohibitions, and does it have a **testing consequence**? If nothing is prescribed, say so: then the plans of the cycles write this sentence and list the modules the cycle touches."*

<!-- ANCHOR:PR-validalas-kihagyas-kerdes -->
*"In the PR round the validation runs again on the code merged with the fresh main branch (the same as on your machine). **May it be skipped** if the green full round of the local validation is for this same code — the main branch has not moved ahead since, and there has been no code change either?"*

<!-- ANCHOR:deploy-kerdes -->
*"Does the project have a **test environment** the cycle can be deployed to before the merge, and where the dev test can run? If so, please give: the name and address of the environment, the build and deploy command **verbatim** (with the `{version}` placeholder), the package tag, the health-check command, the rollout timeout and — **mandatorily** — the **rollback command** that puts the environment back on the previous version. If there is none, say so (`not-needed`, with a one-sentence reason): then the cycle is merged after the version bump, without a dev test. **If there will be one, but the details are not known yet** (for example a later cycle builds the deployer), that is a good answer too: then the section gets the `needed` (how is not worked out yet) or `planned` (we know how, it is just not built yet) state, without a command — the target environment, the allowed targets, and if you know it, which cycle builds it, are enough. If you do not even know whether there will be one: `undecided`."*

_Ask **group by group, one group at a time**, following the sub-headings of the deploy section: (1) **Where** — the target environment and the allowed targets; (2) **Prerequisites** — access, the prerequisite check, tools, secrets (only their names), network; (3) **Build** — the build and deploy command, the tag, and **where the target environment downloads the package from**: if the tag names a registry, does the command upload it there (e.g. a push into a registry), or does it get there another way — the answer goes into the `Package registry` field, and in this case it is mandatory; (4) **Deploy verification** — the health check and its expected result, the running version query, the timeout; (5) **Rollback** — the command and when it is needed, then: *"If the deploy or the dev test fails, which command saves the cause before the rollback (the log of the running instance, the events of the target environment)?"* — the `Failure diagnostics` field; the command should also save the snapshot of the failure into the `$AS_DIAG_DIR` folder as `deploy-snapshot.md` (the **names and keys of the environment variables and of the mounted configuration / secret sources** of the deployed instance, **without values**) — the cause of the failure description can be verified from it; (6) **package-smoke** — *"Can the built package be started locally with the configuration of the target environment (with the variables of the template, with trial values for the secrets), so that a faulty configuration does not surface only in the deploy?"* — on yes the `package-smoke` category goes into the dictionary, and the test plan of the cycles includes it; on no only with a stated exception (`none — <who, when, why>`). The new fields (all except the allowed targets of group 1, the `Rollback command`, the `Build and deploy command`, the `Package registry` of a tag naming a registry, and `package-smoke`) may be skipped._

_**Trial deploy — before the `ready` state.** When the section is set to `ready`, **offer** to try the chain with the current version of the main branch: the `Build and deploy command`, the `Health check`, then the `Rollback command` — with the user's explicit approval, because it touches the target environment. After a success the trace: `python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <version>` (into `.alespec-env/deploy.env`; commit it together with the commit of the section). If the user does not ask for it, the section can still be `ready` — the first deploy at the end of a cycle then states that this is the first run of the chain._

<!-- ANCHOR:deploy-sarkalatos -->
*"Deployment is one of the cornerstones of the development. If we do not settle now **how and when** we can deploy to the development environment — and to a trial target —, a deployment error (a configuration missing from the deployment template, code that behaves differently in the cluster, a certificate that is not used) only shows at the end of the cycle or after the merge, and has to be fixed by hand. If the validation can also deploy to a trial target, the same error shows in the fix loop, where the framework fixes it itself. So I ask about two things separately: the real deploy, and the trial deploy. If there is no answer to one of them yet, that is a good answer too — it gets a stated, open state, and the framework reminds you of it."*

<!-- ANCHOR:proba-telepites-kerdes -->
*"The trial deploy: what can the developer machine (and the CI of the PR round) reach, where the validation can deploy the code of the cycle without replacing the running instance of the shared development environment? (a) a **sandbox** in the development environment (`sandbox` — a separate namespace / project / resource group the machine can deploy to); (b) a **local cluster** on the developer machine (`local-cluster` — a single-machine Kubernetes-like cluster, a container runtime); (c) **nothing** (`not-needed`) — then a local start of the package protects, with a deployment-like configuration; (d) **needed, but we do not know how yet** (`needed`), or **we do not even know whether there will be one** (`undecided`). If (a) or (b) is worked out but not built yet, the state is `planned`, with the mode next to it. And which are the files of the deployment set (templates, charts, manifests, the build file of the package)? — I propose them from the repo."*

<!-- ANCHOR:sandbox-vazlat -->
_the draft keeps the contract in the header of the skeleton: `up` produces the trial set at run time from the final set — `$AS_CYCLE` and a sandbox suffix go into the names, `$AS_VERSION` into the package tag —, deploys to the trial target and waits for the start (following the `Health check`); `smoke` checks at least the start and the health check, and writes the result into `$AS_RESULT_DIR` (preferably JUnit XML); `diag` saves the log of the instance, the events of the target environment, the generated set and a `deploy-snapshot.md` (the names and keys of the environment variables and of the mounted configuration / secret sources, without values) into `$AS_DIAG_DIR`; `down` tears down by name, idempotently. The code: `0` ok · `1` failed · `4` environment error (the trial target cannot be reached, a missing tool or access). The secrets come from the `.alespec-secrets/` folder, no secret goes into the hook. The documentation shows two filled-in examples (dev sandbox · local single-machine cluster)._

<!-- ANCHOR:https-kiemelt -->
*"In an enterprise environment every component runs on HTTPS, and certificate handling is one of the most frequent deployment errors: if the local tests run on plain HTTP, nothing tries out the certificate configuration of the clients, and the error shows only in the deployed environment, with the real certificate chain. So by default the framework expects **HTTPS everywhere** — on the developed application, and on **every mock and helper component** too —, a helper (`local-tls.py`) generates the local certificates per run, and every HTTPS connection gets a positive and a negative test. Do we keep the default, or is there a reason why it will not be so in this project?"*

<!-- ANCHOR:alespec-hibajelentes-kerdes -->
*"If the ale-spec framework gets stuck or behaves wrongly in this project, `/as-report-alespec-issue` writes an analysis about it — where should we forward it to the framework's developers? By default an issue in a GitHub repo (`alespec-repo`) — which one (its address; empty: the framework's own repo)? Sending needs a token for this repo only (`Issues: Read and write`), which you write into the `.alespec-secrets/alespec-issue.env` file, or the logged-in `gh`; it can be Jira (`jira`), a command of your own (`command`), or local only (`local`). And what should be the short code of the project (e.g. `ACME-PAY`) — it shows where the report came from?"*

<!-- ANCHOR:VS1-verzio-kerdes -->
*"Which version is the product at right now? **For a new project `0.0.0`** — nothing has been delivered yet, the merge of the first cycle gives `0.1.0`. If the framework goes onto a **live product**, give the current version (e.g. from `pom.xml`: `2.3.1`) — otherwise the first merge would step the native version back. And is there a **native version file** (`pom.xml`, `package.json`, `.csproj`, `gradle.properties`) that has to be bumped together with `VERSION`? If so, with which command (the `{version}` placeholder is the new version)?"*

<!-- ANCHOR:CS6-ertesites-kerdes -->
*"If the PR round stops, or closes green after a fix, **how should the developer be notified**? (`slack` / `teams` / a free `command` / `none`.) The secret never goes into `conventions.md` — only the NAME of the environment variable. `none` is a legitimate answer in a one-person project, but it has to be an **explicit** answer, not silence."*

<!-- ANCHOR:zaro-uzenet -->
   **The closing message:** the phase's own sentence, then the output of `phase-close.py` — run it, and pass it on **verbatim**; nothing after it. The script gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

   > *"The project conventions are recorded. Cycle management can begin."*

   ```bash
   python3 <platform-scripts-mappa>/phase-close.py --phase 00 --result pass
   ```

   _If the script cannot run, the tail by hand, in the same order:_
   > `Commit: <identifier> — <message>`
   > <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>
   > *Before starting the next phase, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > /as-add-cycles
   > ```
