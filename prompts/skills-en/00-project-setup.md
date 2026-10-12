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

This prompt runs first at the start of a new project, and **can be re-run at any time** — for example to set up Sonar or the deploy later (see "Re-running"). Its purpose is to record the project's conventions, which all further development cycles (02–09) will reference.

---

## Git preparation — init runs on its own branch (BD12)

The `00-project-setup` **itself works on a feature branch** too, with the default name `feature/project-setup`. **Chicken-and-egg order:** detect the *availability* of git right here, at the start; the formal recording of "is there (and will there be) version control" (BD11) happens further below, in the questions.

1. **Detecting git availability:** `git rev-parse --is-inside-work-tree` (or `git rev-parse --git-dir`).
   - **If there is no git / not a git repo** → **do not** create a branch, **do not** PR/merge. Continue directly with recording the conventions; the VCS question below (BD11) records the "NO VCS" flag into `conventions.md`.
   - **If git exists** → run the branch-opening preflight (below), then create and switch to the init branch:

<!-- INCLUDE:shared/git-preflight.md -->

2. **Creating the branch (git only):** after a fresh, clean `main`, `git switch -c feature/project-setup`. From here on, init works on this branch (writing `conventions.md`, commit).
3. **Back-integration at the end of the run:** see "Closing" — according to the `## <sec:cv_merge_strategy>` recorded in `conventions.md` (BD7/BD15), PR or direct merge into `main`; if there is no decision/remote, the **default is direct merge** (BQ7).

---

## Your task

Create a `conventions.md` file in the project root according to the structure below. Fill in each section together with the developer — ask questions wherever the decision is not obvious. The technologies (e.g. Playwright, pytest) and settings appearing in the structure are **recommended defaults**; these must be customized based on the project's actual tech stack (e.g. Node/Jest, Go/go test, etc.).

For the sections below you **must actively ask** (it is not enough to just pre-fill):

- **Presence of version control (BD11 — GATE, first):** <!-- INCLUDE:lang/00-project-setup.md#BD11-vcs-kerdes --> You already detected the *availability* of git in the "Git preparation" step; here you record the intent. If there **is none and will be none**, write into the `## <sec:cv_git_conventions>` section **explicitly**: <!-- INCLUDE:lang/00-project-setup.md#BD11-nincs-vcs-flag --> This flag **gates** all git steps of 01 (and the other phases): in that case there is no `git switch -c`, no branch warning, no commit there — only the `specs/cycle-NN-<name>/` folder + roadmap is created.
- **<field:f_default_flow>:** ask about the nature of the tasks, and based on that record a default working mode: <!-- INCLUDE:lang/00-project-setup.md#flow-kerdes --> Write the answer into the **<field:f_default_flow>** field of the `## <sec:cv_methodology>` section.
- **Architecture (before the test stack):** <!-- INCLUDE:lang/00-project-setup.md#architektura-kerdes --> Write the answer into the `## <sec:cv_architecture>` section: one layer per row into the layer table (`<field:f_layer>` · `<field:f_arch_contains>` · `<field:f_arch_may_call>`) — the layer name is a short, one-word identifier, because the plans of the cycles refer to it **verbatim** in the `<field:f_layer>:` field, and the gate checks it —, the rest into the **<field:f_arch_processing_model>** and the **<field:f_arch_test_consequence>** field. If nothing is prescribed, the only line of the section is `<status:arch_none>` — the answer said out loud, not silence. The section may carry a technology-specific rule as well (a forbidden call of a framework, the tool of testing): the phases read it from here.
- **<sec:cv_test_framework>:** <!-- INCLUDE:lang/00-project-setup.md#teszt-stack-kerdes -->
- **Test reporting (TR3 — MANDATORY question, after the test stack):** <!-- INCLUDE:lang/00-project-setup.md#TR3-riport-kerdes --> Enter the answer into the **table** of the `## <sec:cv_test_reporting>` section (category / tool / command / artifact). **This section may not be left with a pre-filled default** — either real commands go into it, or the user explicitly states that there is no report generation, in which case the `**<field:f_report_required>:**` field is `no` + justification. If the tool can produce multiple formats, **recommend a single-file HTML** (the report goes into the cycle's git diff). **Run the report command once as a trial before writing it in** (`--version`, or the command on an empty input), and the command of a version-dependent CLI pins the **major version** (`npx allure@3 …`, not `npx allure …`): an `npx` without a version resolves the latest one, and a major version change can take the flags with it — this trial reveals it now instead of in the first validation round.
- **Test execution (KT1 — MANDATORY question, after the test reporting):** <!-- INCLUDE:lang/00-project-setup.md#KT1-futtatas-kerdes --> Enter the answer into the `## <sec:cv_test_execution>` section: the category dictionary into the `**<field:f_test_categories>:**` field, the per-category commands into the **project-level run table** (the column schema is **identical** to the machine-readable run table of `plan.md` — TP4/b), and the per-category globs into the **Test file locations** table. This section serves **two consumers**: the out-of-cycle execution of the `/as-run-tests` helper command and the discovery of the test inventory of `08-doc-sync` (LD5). **Do not leave it with a pre-filled default**, and for a `remote` category the EV3–EV5 rules apply (literal target host, probe, `localhost` ban).
- **Sonar (MANDATORY series of questions, after the test execution, before the static checks):** <!-- INCLUDE:lang/00-project-setup.md#sonar-interju --> The answers go into the `## <sec:cv_sonar>` section, naming the source file (the location of the scanner settings, the special settings). The section **cannot be skipped**. If there is no central server, and the user does not ask for a permanent, tokened local Sonar, the `Sonar mode` is **`local`** — you do not ask this, you state it: **the framework manages** the project's own labelled container (persistent storage, `127.0.0.1`, without a token; the scanner command gets no `-Dsonar.token`), and after the answer you run `init-local` and the trial start (according to the template). Every other server — the central one, or on the user's request a tokened Sonar running permanently on their machine — is `remote`: its address goes into `.alespec-env/sonar.env`, the token into `.alespec-secrets/`; if a `remote` server runs on the local machine and is not running when it should, you offer to start it (with a question, not by yourself). `sonar_common.py check` reports a missing piece of `remote` data with its name and place. **The `none` mode is not an offer:** you write it in only on the user's explicit instruction, and the field records who said so and when (`none — <the user's instruction, date>`). **There is no own Sonar report generator:** if you find such a script in the project (for example an inherited `generate_sonar_report.py`), ask about retiring it — the Sonar report is produced by `sonar-gate.py` (`--out`), the `Code quality` row of the report table points at that output.
- **Static and security checks (MANDATORY question, after the Sonar questions):** <!-- INCLUDE:lang/00-project-setup.md#statikus-ellenorzes-kerdes --> Enter the answer into the table of the `## <sec:cv_static_checks>` section: per row the name of the check, the run command **verbatim**, and what counts as a failure (`exit code ≠ 0`, or in the row of the Sonar analysis the thresholds of `sonar-gate.py`). If the project uses Sonar, the scanner command goes **here** (the `sonar` row), not into the pipeline: the validation runs from this list locally and in the PR round as well, the pipeline only provides the environment. An empty list is an explicit answer too — then the table stays empty, and the user says so, not silence. No placeholder command may remain in it. The fourth column is the `Phase` (`implement`, `validate`): an `implement` row is run by `06` at the end of the phase — only a quick check without a server —, the `sonar` row and the heavy scanners are `validate` only. **The binding check of the configuration:** ask whether the project has (or should have) a test or a command that binds **every key** of the real, deploy-time configuration file, and fails on a key without a binding (outside a justified exception list) — because a key the code does not read, or one the framework silently drops, only surfaces in the deployed environment. If there is one, it becomes a row of the list (`implement` or `validate`).
- **Further security checks (after the static checks question):** <!-- INCLUDE:lang/00-project-setup.md#biztonsagi-szkenner-kerdes --> The chosen tool goes into the static table, the command verbatim (preferably `podman run --rm …`); for a tool giving SARIF the `Failure` is `sarif: <file> ≥ <severity>`, otherwise `exit code ≠ 0`.
- **Merge strategy + back-integration (BD7/BD15):** ask about the git provider (GitHub / Bitbucket Cloud / Bitbucket Server / GitLab / Local), then **try out access** with the appropriate command (see the Merge strategy section). If the access test fails, **do not close `conventions.md`** — ask for the token / URL / permissions to be fixed, or for an alternative provider / local merge to be chosen. This is the **single source of truth** for how a finished branch gets back into `main` (PR or direct merge) — this is used by 09 (cycle merge), the 01/00 branch warning, and the back-integration of the branch of the 00 setup too. If there is no decision/remote, the default is **direct merge** (BQ7). _(Only fill in the `## <sec:cv_merge_strategy>` section — do not introduce a new field.)_
- **Review and merge (RM8 — MANDATORY question, after the Merge strategy):** <!-- INCLUDE:lang/00-project-setup.md#RM8-review-merge-kerdes --> Write the answer into the `PR submission` and `SDD mode` fields of the `## <sec:cv_review_and_merge>` section. **The field names and the values are English literals** — do not translate them, because the cycle-closing skills match on them.
- **Skipping the PR round (only with `PR submission: yes`, after Review and merge):** <!-- INCLUDE:lang/00-project-setup.md#PR-validalas-kihagyas-kerdes --> Where the answer goes: `Skip PR validation if unchanged`. In a project without PRs the field is `n/a`.
- **Sonar in the PR round (only with `PR submission: yes` and a `local` Sonar, after the PR round question):** <!-- INCLUDE:lang/00-project-setup.md#sonar-ci-kerdes --> Where the answer goes: the `Sonar in CI` field of the Sonar section (`container` / `none`); in every other case `n/a`.
- **Deploy and trial deploy (DP1 — MANDATORY series of questions on both paths, after the PR-round question):** <!-- INCLUDE:lang/00-project-setup.md#deploy-sarkalatos --> Say this paragraph before the questions. You settle two questions **separately**:
  **(1) The real dev deploy** — who, when, from where. With `PR submission: no` the end of the cycle (`/as-merge-deploy-test`) deploys from the developer machine: <!-- INCLUDE:lang/00-project-setup.md#deploy-kerdes --> Write the answer into the fields of the `## <sec:cv_deploy>` section (the cycle closes with a dev test if the **<field:f_deploy_command>** is a real command). **You must not close the section without a rollback command** — the skill does not start the deploy. If there is no test environment, the fields stay `—`. In a PR project the real deploy belongs to the project's CI/CD after the merge: the command fields of the section are `—`, the **<field:f_deploy_state>** is `<status:deploy_none>`.
  **(2) The trial deploy** — on both paths (the full round of the validation uses it locally and in the PR round too): <!-- INCLUDE:lang/00-project-setup.md#proba-telepites-kerdes --> The **<field:f_deploy_files>** field gets the patterns of the files of the deployment set: **propose** them from exploring the repo (the typical places: `deploy/`, `k8s/`, `helm/`, `charts/`, `manifests/`, `Dockerfile*`, `docker-compose*`, `*.tf`), and the user approves. The **<field:f_trial_deploy>** field gets the mode: `<status:trial_sandbox>` · `<status:trial_local_cluster>` · `<status:trial_none> — <reason>` · `<status:trial_undecided>`. In `<status:trial_sandbox>` or `<status:trial_local_cluster>` mode you **write a draft** into `.alespec-hooks/sandbox.sh` (the installer's skeleton) from the project's own deployment set (based on the **<field:f_deploy_command>** and the **<field:f_deploy_files>**, following the template: <!-- INCLUDE:lang/00-project-setup.md#sandbox-vazlat --> ), you delete the marker line (`ALESPEC-SKELETON`) from the draft, the user approves it, and you try it out with **one trial run** (`up` → `smoke` → `down`, with the explicit approval of the user, because it touches the trial target). The framework prescribes no technology: the draft builds on the project's own tools. In that case the `sandbox` category also goes into the category dictionary of `## <sec:cv_test_execution>` (the plan of a cycle that affects the deployment calls the hook with this category). **If we do not know yet:** you do not guess, and you do not stay silent — the field is `<status:trial_undecided>` (for the real deploy the existing `<status:deploy_under_construction>`), and the closing message states that this is open, and how it can be filled in later (`/as-project-setup deploy`).
- **Notification (CS6/CS7):** <!-- INCLUDE:lang/00-project-setup.md#CS6-ertesites-kerdes --> Where the answers go: `Notification channel`, `Notification secret (env var)`, `Notification command`. **NEVER write the value of the secret into `conventions.md`** — only the name of the environment variable (the same rule as for the `SONAR_TOKEN` of Sonar).
- **HTTPS and certificates (MANDATORY, after the deploy):** <!-- INCLUDE:lang/00-project-setup.md#https-kiemelt --> Say this paragraph before the question. The answer goes into the **<field:f_https_everywhere>** field of the `## <sec:cv_tls>` section: its default is `yes` — the developed application, **every mock and every helper component** runs on HTTPS, locally and in the tests too; `no` only with a reason (`no — <reason>`; without a reason `run-tests.py --deploy-state` reports it with `exit 2`). If a single component cannot do HTTPS (for example a third party's HTTP-only tool), that is listed not here, but in the plan of the cycle as an exception (`HTTP exceptions`). The **<field:f_local_tls>** field gets the source of the local certificates: by default the framework's `local-tls.py` helper (a local CA and server certificates generated per run, with negative cases, into the gitignored `.alespec-tls/` folder); if the project has its own tool, name it with a reason.
- **Ale-spec issue reporting (MANDATORY, after HTTPS):** <!-- INCLUDE:lang/00-project-setup.md#alespec-hibajelentes-kerdes --> The answer goes into the `## <sec:cv_alespec_issue>` section: **<field:f_ai_target>** (`alespec-repo` — the default · `jira` · `command` · `<status:ai_target_local>`), **<field:f_ai_project_code>** (a short, unique identifier — **mandatory for every target**: it shows where the report came from), and the data of the target: with `alespec-repo` the address of the target repo — this does **not** go into `conventions.md` but into the tracked `.alespec-env/alespec-issue.env` file (`ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>`; if the developer gives no address, the line is left out, and the source address of the installed framework applies), with `jira` the **<field:f_ai_jira_project>**, the **<field:f_ai_jira_url>** and the **<field:f_ai_jira_token>** (the NAME of the variable — the token is in `.alespec-secrets/`), with `command` the **<field:f_ai_command>** (with the `{file}` and `{title}` placeholders). With the `alespec-repo` target explain the two ways of access: (a) a GitHub token, only for the target repo, with `Issues: Read and write`, in the gitignored `.alespec-secrets/alespec-issue.env` file (`ALESPEC_ISSUE_GITHUB_TOKEN=<token>`) — **the developer writes it in themselves**, you do not ask for the token, do not write it and do not read it; the report then goes through the GitHub API, without `gh`; (b) without a token the logged-in `gh` (try it with `gh auth status` and `gh repo view <owner>/<repo> --json name`). If neither is there, state that the reports stay local until the access is there (the target can still be written).
- **Versioning (VS1 — MANDATORY question, in a no-VCS project too):** <!-- INCLUDE:lang/00-project-setup.md#VS1-verzio-kerdes --> **Check the initial value for semver form** (`MAJOR.MINOR.PATCH`: three non-negative integers, without a leading zero) — accept no other form, ask again. Write it into the **`VERSION`** file in the project root (one line), and the command into the **<field:f_version_sync_command>** field of `## <sec:cv_versioning>` (`—` if there is no native version file). **Do not overwrite an existing `VERSION`** — ask whether it is the current version. The framework does not read the native file, so only the user knows the initial value.
- **Branch naming strategy (BD8 — only if there is VCS):** ask:
  - Does the branch name need to start with a **Jira ticket number**? (if yes: in what format)
  - Do feature branches start with a **`feature/` prefix**?
  - **Or** point to a document where these are clarified (we take the rule from there).
  Write the answer into the **<field:f_branch_naming>** field of `## <sec:cv_git_conventions>`. **Default** (if the user has no preference): `feature/cycle-NN-<name>` (the folder name is always without prefix, plainly `cycle-NN-<name>` — BD3). A small branching rule (prefix, Jira ticket) can go **verbatim** into `conventions.md`.
- **`.gitignore` — the `test-runs/` entry (KT7, only with VCS):** if the project has a version control system, check `.gitignore`:

  ```bash
  grep -qxF 'test-runs/' .gitignore 2>/dev/null && echo "MAR_BENNE" || echo "NINCS_BENNE"
  ```

  If it is `NINCS_BENNE`, offer to add it: <!-- INCLUDE:lang/00-project-setup.md#KT7-gitignore-felajanlas --> Write into `.gitignore` only **after approval**, and add **exactly this one line**: `test-runs/`. If they say no, record it, and **do not ask again**. _(This is the result tree of the out-of-cycle runs of `/as-run-tests`: machine-dependent, regenerable, and per D8 never cycle evidence — in version control it is only noise.)_
- **API policy / API design guideline (BD9):** <!-- INCLUDE:lang/00-project-setup.md#BD9-api-guideline-kerdes --> The pointer goes into the `## <sec:cv_references>` section, so phases 02–03 can work from it.
- **Large external rule documents (BD10 — hybrid: pointer + excerpt):** if the user points to a **large** document (API guideline, extensive branching policy), do **NOT** put it into `conventions.md` with full text (every phase would pull it in → token bloat). Instead: **(a)** a pointer into `## <sec:cv_references>` (source path/URL + one-line description of what it governs); **(b)** have the `as-researcher` subagent read it in **once**, and have it produce a compact, normative **rule checklist** (concrete do/don't points), which goes into `conventions.md`. The deep/rare details are read on-demand by the consuming phase (branching → 01, API → 02–03) via the `as-researcher`. The pointer preserves the source, so the excerpt can be regenerated if the document changes. **The architecture points of the document** (layers, call direction, processing model and its prohibitions) go not into the excerpt but into the `## <sec:cv_architecture>` section — that is where the plan, the gate and the analysis look for them.

Do not start a spec, plan, or implementation. This step only records the project's conventions.

---

## Context loading rules

- Only gather as much information about the project as is needed to fill in `conventions.md`.
- If the project already contains existing code and a deeper understanding of a component is needed, call the `as-researcher` subagent (Mode B) — it returns only a summary, the raw file content does not enter the main context.

<!-- INCLUDE:shared/subagent-missing.md -->

## Questioning rules

- Ask only **one** question at a time.
- If the user's answer opens up a further question, add it to the list.
- Keep iterating until every section is filled in.

## Stopping rules

- If the user's answer contradicts previously recorded conventions, point out the contradiction and ask for clarification.
- If the user chooses a technology you have no information about, point this out and ask them to provide a reference or documentation.

---

## conventions.md structure

```md
<!-- INCLUDE:lang/00-project-setup.md#conventions-sablon -->
```

---

## Re-running — adding or changing one setting

If `conventions.md` is already **complete** (every section is filled in) and the user starts the skill again, this is not a new project: ask **in one question** which section (sections) we set up again — for example `Sonar`, `Deploy`, `Static and security checks`, `Notification` — and ask only its questions, in the order of "Your task". You do not touch the other sections, and you do not ask about them again. If the command already carries the name of the section (`/as-project-setup deploy`), you do not ask: you start with the questions of that section (`deploy` is the whole "Deploy and trial deploy" series, the trial deploy included).

- **The git steps:** if the working tree is on the branch of a running cycle, ask whether the change should be part of the cycle (then you commit on the cycle branch, per the `conventions-change` rule), or separate (then per "Git preparation", on the `feature/project-setup` branch, from the main branch).
- **The closing:** the quality-check points of the re-configured section (below) are just as mandatory as on the first run; you do not re-run the points of the other sections.
- **The old layout:** if the project carries the framework's old settings layout (the old `secrets/` folder, `Sonar mode: central`, the Sonar address in `conventions.md` instead of `.alespec-env/`), this path walks it over: the secret files into `.alespec-secrets/`, the Sonar data into `.alespec-env/sonar.env`, `remote` instead of `central` — every step with the user's approval, without reading the content of the secrets.

## Continuing after an interrupted run

If phase 00 was interrupted and continues in a new session:

```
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
1. Is every section filled in (no pre-fill placeholder left empty)?
2. Has the Test framework been agreed with the developer (not just left as the default without confirmation)?
2.a/b **Is the `**<field:f_artifact_path_base>:**` field filled in (TR5/b)?** — for a new project, `round-folder`. Without this, the `07-validate` TR3 gate stops with `exit 2`.
2.a **Is the `## <sec:cv_test_reporting>` section filled in with real data (TR3)?** — the table contains actual report-generating commands and artifact names, **or** the `**<field:f_report_required>:**` field is `no` + justification. A template placeholder (`<command>`, `<the chosen runner>`) may not remain: the `07-validate` gate reads this table, and with a placeholder every cycle would fail.
2.c **Is the `## <sec:cv_test_execution>` section filled in (KT1)?** — there is a category dictionary in the `**<field:f_test_categories>:**` field, every category of the project-level run table has a real command, the cells of the project-level table are runnable (`run-tests.py --table-source conventions --lint` → `exit 0`: the `Prerequisite`, `Command` and `Cleanup` cells hold commands only, the explanation stays outside the table), and the `### Test file locations` table gives a glob (or an explicit `—`) for every category. Without this `/as-run-tests` cannot run, and the test inventory gate of `08` (`test-inventory-check.py`) cannot discover anything.
3. Is the Merge strategy filled in, and has the access validation **run successfully** (or has the developer explicitly chosen local merge)?
4. Do the ports, env variables and Sonar (if any) sections reflect the reality of the project?
4.a **Is the `## <sec:cv_static_checks>` list filled in or explicitly empty?** — every row holds a real command (no placeholder), and if there is Sonar, the scanner command is in the `sonar` row. Without this the static step of `07-validate` stops with `exit 2`. The table has four columns (`Phase`), and the `sonar` row is `validate`.
4.b **Is the gate of the Sonar section green?** — `python3 <platform-scripts-mappa>/sonar_common.py check conventions.md` → `exit 0`: the section exists, the `Sonar mode` is valid, and a `none` records the user's instruction. `exit 2` → fill in the printed gap before closing.
4.c **Is the `## <sec:cv_architecture>` section filled in?** — either a layer table with real layer names (without a placeholder row) and / or a processing model, or the `<status:arch_none>` said out loud.
5. Is the **<field:f_default_flow>** field of `## <sec:cv_methodology>` set to the value agreed with the developer (`full` or `simplified`), with no placeholder left?
6. **Is the VCS flag of `## <sec:cv_git_conventions>` set (BD11):** either git, or explicit "NO version control …"?
7. **Alongside VCS: is the Branch naming strategy field filled in (BD8)** (default `feature/cycle-NN-<name>`, or the organizational rule/pointer)?
8. **If the user pointed to an API design guideline / large policy (BD9/BD10):** is the pointer there in `## <sec:cv_references>`, and for a large document, the compact rule checklist produced with the `as-researcher`?

9. **Is the `## <sec:cv_review_and_merge>` section filled in and free of contradictions (RM8)?** **Reject the following combinations at write time** — a configuration error is cheaper to catch here than at the end of every cycle:
   - `SDD mode: centralized` + `PR submission: no` → **rejected** (the centralized path is PR-triggered by definition);
   - `Notification channel` ≠ `none` with an empty `Notification secret (env var)` → **missing mandatory field**;
   - `Notification channel: command` with an empty `Notification command` → **a missing mandatory field**;
   - **`SDD mode: centralized` but no `.ci/` folder in the project root → STOP.** The framework was not installed in centralized mode, so the CI has nothing to call. Ask for the installer to be re-run: `./install.sh --platform <p> --path . --force --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|command>`. The other way round (`SDD mode: isolated` + an **existing** `.ci/`) is only a **warning**: the CI entry point is there, but the process does not use it. This cross-check is needed because the CI agent is decided at **build time** while `SDD mode` lives in `conventions.md` — the two live in separate places, so they can drift apart.

   **In a no-VCS project (BD11) the whole section is `n/a`**, and the cycle closes after `08-doc-sync`: none of `as-merge-deploy-test` / `as-create-pr` / `as-merge` runs.
9.b **Is the `## <sec:cv_deploy>` section free of contradictions?** If the **<field:f_deploy_command>** is a real command, the **<field:f_deploy_health_check>**, the **<field:f_deploy_rollout_timeout>** and the **<field:f_deploy_rollback_command>** are filled in too (**reject** it without a rollback command); if the command is `—`, the other fields are `—` too, and the **<field:f_report_phases>** does not list `dev-test`. The **<field:f_deploy_state>** field is one of the three states (`ready` · `under construction` · `none`), and the machine check of the section is green: `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --conventions conventions.md` → `exit 0` (`ready` only with a real command, health-check and rollback command; `under construction` and `none` without a command). **Do not write a working command for a deployer that does not exist yet:** if a cycle builds the deployer only later, the state is `under construction`. In the `ready` state `--deploy-state` also checks that next to a tag naming a registry **<field:f_deploy_registry>** is filled in, and that the exception of **<field:f_package_smoke>** (`none — …`) has a reason; is the `package-smoke` row or the stated exception there (the category in the dictionary), and was the question of **<field:f_deploy_diagnostics>** asked. The trial deploy offered (on success `.alespec-env/deploy.env` in the commit). The **<field:f_deploy_files>** and the **<field:f_trial_deploy>** are filled in (mandatory next to a `<status:deploy_ready>` deploy, and `--deploy-state` reports their absence with the name of the field); in `<status:trial_sandbox>` / `<status:trial_local_cluster>` mode the hook is filled in (`--deploy-state` prints it; next to a skeleton hook `exit 2`), and the trial run has run; `<status:trial_none>` only with a reason.
9.c **Is the `## <sec:cv_tls>` section filled in?** — the **<field:f_https_everywhere>** is `yes`, or `no — <reason>` (`run-tests.py --deploy-state` reports a `no` without a reason with `exit 2`), and the **<field:f_local_tls>** names the source of the local certificates.
10. **Have the CI agent and the notification been tried out?** The same rule as for the access of the merge provider: a non-interactive run that turns out not to work first on a live PR fails in the worst possible place.

    <!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    # only with `SDD mode: centralized` — trying out the WIRED-IN CI agent
    bash .ci/ci-run-skill.sh --selftest

    # if `Notification channel` is not `none` — a trial notification, without really sending it
    python3 <platform-scripts-mappa>/notify.py --channel <channel> --dry-run \
      --title "alespec init" --body "Trial notification from phase 00"
    ```

    If the selftest reports an error (missing CLI, an obsolete switch, a missing env var), **do not close `conventions.md`** — either fix it, or the user chooses another agent / the `command` branch / `Notification channel: none`. A missing env var is a **speaking error**, not a silent skip: a silent notifier is worse than none.
11. **Does `VERSION` exist, is it a semver, and is the <field:f_version_sync_command> filled in (or `—`)?** If there is a command, **run it once with the current version** (`{version}` replaced by the value of `VERSION`): it has to run successfully, and the version in the native file must not change — this shows at once that the command works and that the initial value matches the native version. If the native file changed, the initial value is wrong: ask back.

If any of these is not, complete it before closing.

### Commit, back-integration and notification

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

If the quality check has passed:

1. **Commit (VCS only) — on the `feature/project-setup` branch** (BD12):
   ```bash
   git add conventions.md VERSION .alespec-hooks/ && git commit -m "cycle-NN: 00-project-setup"
   ```
   _(Phase 00 is not cycle-specific; the `cycle-NN:` prefix refers to the first cycle — e.g. `cycle-01: 00-project-setup`.)_
2. **Back-integration into `main` (VCS only) — according to `## <sec:cv_merge_strategy>` (BD7/BD12):** based on the provider recorded in the section, **submit a PR** or **direct merge** into `main`; if there is no explicit decision/remote, the default is **direct merge** (BQ7). Before a destructive step (merge/branch deletion), ask for user confirmation.
3. **No-VCS branch (BD11):** if according to `conventions.md` there is no version control, steps 1–2 are skipped — the mere existence of the `conventions.md` file is the "done" marking, without branch/commit/merge.
4. If the **<field:f_trial_deploy>** is `<status:trial_undecided>`, or the **<field:f_deploy_state>** is `<status:deploy_under_construction>`, the closing message states in one sentence that this is open (until then a deployment error only shows at the end of the cycle or after the merge), and that it is filled in with `/as-project-setup deploy`.
5. Notify the user:

<!-- INCLUDE:lang/00-project-setup.md#zaro-uzenet -->
