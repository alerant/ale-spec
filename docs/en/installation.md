# Installation

← [Back to the main page](../../README.md) · [Page index](README.md)

Setting up the AleSpec framework in the target project is extremely simple and automated with the help of the bundled installer script.

Updating, uninstalling and what to do when the installer stops: [Updating, uninstalling, troubleshooting](upgrade.md).

## Prerequisites

- **Python 3.9 or newer** (the details at step 2);
- **git** (a project without version control is possible too, but then there is no branch and no commit);
- **bash 3.2+** (Linux, macOS) or **PowerShell 5.1+** (Windows) for the installer;
- the **authenticated CLI or IDE** of the chosen platform: Claude Code (`claude`), Codex CLI (`codex`), Google Antigravity CLI (`agy`), Cursor Agent CLI (`cursor-agent`) or GitHub Copilot (`copilot`).

## Installation steps:
1. Open a terminal in the root of the `alespec` repository.
2. Run the installer script:
   * **Linux/macOS:**
     ```bash
     ./install.sh
     ```
   * **Windows (PowerShell):**
     ```powershell
     .\install.ps1
     ```
   * **Prerequisite: Python 3.9 or newer.** The installer does not only check that a Python command exists — it runs it and checks its version. `install.sh` checks `python3`: if it is missing it stops with "Python was not found on the system!", if it cannot be run or is older than 3.9, with "Python is too old or cannot be run". `install.ps1` tries the commands by running them — on Windows in the order `py -3`, `python`, `python3` (elsewhere `python3`, `python`, `py -3`) — and picks the first one that is at least 3.9; if none fits, the error names the minimum version and the commands tried. (On Windows `python3` is often just the Microsoft Store placeholder, which is why it comes last.)
   * **The chosen command is written into the installed files.** In the installed skills and agents the calls of the framework scripts (`python3 <scripts-folder>/…`) are installed with the chosen command, e.g. `py -3 .claude/scripts/…`; the framework source is unchanged. If the machine later has a different Python, the shared note of the skills makes the agent retry with `python3`, `python`, then `py -3` — reinstalling fixes it permanently.
   * **Old Windows code page.** The scripts switch their output to UTF-8 when the console is not UTF-8, so an old code page (e.g. cp1252) no longer makes them stop with a `UnicodeEncodeError`.
3. The script greets you interactively and asks for the root folder of your target project.
   * *Tip:* while typing the path you can auto-complete folder names with the **Tab** key, and **pressing Tab twice** lists the contents of the current directory.
   * **On reinstall the most recent target folder is offered automatically** — the script prints it and accepts it on an empty Enter (the same on Linux, macOS and Windows). For this the installer uses the **`history`** file in the repo root (`LAST_PROJECT_PATH`, `LAST_PLATFORM`, `LAST_INSTALL`). Only a target folder given here, interactively, writes the file; a `--path` run (scripts, CI) leaves it untouched. The file is machine-specific, so `.gitignore` excludes it; if the folder stored in it has disappeared in the meantime, the script says so and asks for a new one.
4. Select the AI agent platform you use (1–7). Antigravity has two rows: `1) Google Antigravity CLI (agy 1.2.11 or newer)` and `2) Google Antigravity CLI — legacy, before agy 1.2.11 (deprecated)`. If `agy` is on the `PATH`, the installer prints its version and marks the matching row "(recommended)". When the legacy row is chosen, it warns (a newer CLI does not load `agent.json`, the subagents cannot be invoked) and asks for confirmation (`[y/N]`); on no it returns to the menu.
5. Select the **two languages** — see the *Language settings* section below. Both have a default, acceptable with Enter:
   * **Language of the prompts** (what the agent *reads*): `1) English [default]` / `2) Hungarian`; below them, greyed out and without a number, the planned languages (German, Spanish, Polish — *coming soon*), not selectable yet
   * **Language of the project** (what the agent *writes*): `1) English [default]` / `2) Hungarian`; below them, greyed out and without a number, the planned languages (German, Spanish, Polish — *coming soon*), not selectable yet
6. Select **where the git repository is hosted** (the pull requests, the CI check and the PR comments go there): `1) GitHub` · `2) GitLab` · `3) Bitbucket Cloud` · `4) Bitbucket Server` · `5) Local (no PR)`; `6) Azure DevOps` is grey and cannot be chosen yet (the installer says it is not implemented and asks again — the earlier answers stay). On **Enter** the provider is not decided now, `/as-project-setup` asks for it; if an earlier installation already recorded one, Enter keeps it (the menu names it: `[default: keep gitlab]`). Then comes the mode of the cycle end (below); with Bitbucket and `Local` its centralized row is grey.

**Non-interactive (scripted) installation.** If you give **no** flag at all, the interactive route above runs unchanged. With flags, however, it can be automated:

```bash
./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/project
```

| Flag (`install.sh`) | PowerShell | Value | Default |
|---|---|---|---|
| `--platform` | `-Platform` | `claude` \| `codex` \| `antigravity` \| `antigravity-legacy` (deprecated, only with `--force`) \| `cursor` \| `copilot` | — (asks) |
| `--prompt-lang` | `-PromptLang` | `hu` \| `en` | `en` |
| `--project-lang` | `-ProjectLang` | `en` \| `hu` | `en` |
| `--path` | `-Path` | the directory of the target project | — (asks) |
| `--force` | `-Force` | overwrite on conflict; a differing Copilot model too (not one kept deliberately before) | — |
| `--on-copilot-settings` | `-OnCopilotSettings` | a differing `model` / `effortLevel` key of `.github/copilot/settings.json`: `overwrite` — the framework value (a kept one too), `keep` — the project value stays, lastingly; stronger than `--force` | `overwrite` · `keep` |
| `--sdd-mode` | `-SddMode` | `isolated` \| `centralized` | `isolated` |
| `--ci-agent` | `-CiAgent` | `claude-code` \| `cursor` \| `copilot` \| `antigravity` \| `command` | — (asks with `centralized`) |
| `--ci-agent-command` | `-CiAgentCommand` | the template of the `command` branch, with a `{prompt}` placeholder (it is substituted as one shell-quoted word, so it needs no quotes of its own) | — |
| `--git-provider` | `-GitProvider` | `github` \| `gitlab` \| `bitbucket-cloud` \| `bitbucket-server` \| `local` — where the repository is hosted; `azure` is not implemented yet (an error, `exit 2`); with `--sdd-mode centralized` only `github` or `gitlab` | — (asks interactively; on Enter and in a non-interactive run the value of the previous installation stays, if there is none, there is no value and `/as-project-setup` asks; the "not decided" state only comes back by uninstalling) |
| `--ci-agent-permissions` | `-CiAgentPermissions` | `rules` \| `skip` — only with `--ci-agent antigravity`: `rules` = a rule list merged into the runner's `settings.json` (the project's commands from the `AS_CI_ALLOWED_COMMANDS` env var), `skip` = `--dangerously-skip-permissions` (only on a disposable, isolated runner — there it is the recommendation, because the `rules` mode stops on a command outside the list; the installer warns) | `rules` |
| `--docs-base-url` | `-DocsBaseUrl` | the base of the documentation link in the closing messages (also as an environment variable: `ALESPEC_DOCS_BASE_URL`) | `https://github.com/berkiadamalerant` |
| `--docs-url-template` | `-DocsUrlTemplate` | the full link template with `{ref}`, `{lang}`, `{page}`, `{anchor}` placeholders — overrides the GitHub form built from the base (any other placeholder is an installation error) | — |
| `--training-mode` | `-TrainingMode` | training mode, without a value: the short version of `05-analyze`, `07-validate` and `validate-quick-flow` is installed (see [Training mode](#training-mode---training-mode)); only with `--sdd-mode isolated` | — (off; a reinstall without the switch brings back the full versions) |
| `--help` | `-Help` | help | — |

**Documentation link in the closing messages.** Wherever a phase or a helper command offers the next step (the closing messages, the continuation messages of a stop), a line **before** the copyable command points to the description of the offered step (the order of the closing message: the commit line → the link → the `/clear` → the command; the tail is written by `phase-close.py`, the links come from the `phase-close-links.json` table generated by the installer, made with the same resolver): `<base>/ale-spec/blob/<ref>/docs/<project-language>/<page>.md#<anchor>`. The `<ref>` is the installed version: the tag of the source if you installed from a tagged commit, otherwise the SHA of the commit, without git `main` — so the link leads to the documentation that belongs to the installed skills. The installer prints the resolved form in its summary. For GitLab (`/-/blob/`), Bitbucket (`/src/`) or a company mirror, `--docs-url-template` gives the full form. With a private repository the link opens only for those who have access.

If flags are given partially, it uses the ones provided and asks for the rest interactively. **On a conflict without `--force` the non-interactive mode STOPS** — it does not overwrite silently. The differing Copilot model is an exception: non-interactively without `--force` the installer **does not stop**, it keeps the value of the project and warns (unmarked — the next `--force` sets it to the framework value).

### The mode of the cycle end and the CI agent

`--sdd-mode` decides how a cycle closes: **isolated** (everything runs on the developer's machine) or **centralized** (after the PR is submitted, the code review and the validation run on the CI/CD, up to the green check — a human merges the PR). With the centralized answer the installer creates the **`.ci/` folder** in the project root with the CI entry points, and **wires the value of `--ci-agent` into them**. The choice also gives the `SDD mode` field of `conventions.md`: `/as-project-setup` does not ask about it, it writes it from the `.ci/` folder (present → `centralized`, absent → `isolated`). Another mode needs a reinstall with the other `--sdd-mode`.

**The git provider is decided at installation time too** (`--git-provider`, interactively step 6 of the menu): the installer writes it into the registry (`git_provider`, below) and, on the centralized path, into the `.ci/` entry points (`CI_PROVIDER`); `/as-project-setup` takes it from there into the `Provider` field of `conventions.md` and does not ask again (another provider needs a reinstall with the other `--git-provider`). The centralized path only works with a provider that has PRs and CI support: with `--sdd-mode centralized` the provider can only be `github` or `gitlab` — with `bitbucket-*` or `local` the installer stops ("Centralized SDD needs GitHub or GitLab …", `exit 2`), for a value inherited from an earlier installation too. Without a provider the centralized installation works as before: the CI scripts recognize the provider from the runner.

```bash
./install.sh --platform claude --path . --force \
             --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
```

`.ci/` is **owned by the framework** (a reinstall overwrites it), while **`.alespec-hooks/`**, created in both modes, is **owned by the project** (the installer only creates the missing `sandbox.sh` skeleton and never overwrites an existing one — see below), and the CI agent is **decided at build time**, like the two languages — there is no `CI agent` field in `conventions.md`. The model and effort of the main agent come on every CI branch from the `<platform>.ci_agent` entry of `models.json` (`claude`, `copilot`, `cursor`, `antigravity` — the `command` branch has none), the installer burns them into `.ci/ci-run-skill.sh`; after a change a reinstall is needed ([Model selection](model-selection.md)). The `antigravity` CI agent is the `agy` CLI (`agy -p`, 1.2.11+); its permission mode comes from `--ci-agent-permissions` — details: [CICD](centralized-ci.md).

**The details of how it works — the chain, the `.ci/` entry points, the provider setup, the secrets and troubleshooting:** [CICD in ale-spec](centralized-ci.md).

### Training mode (`--training-mode`)

For teaching and practice: with the `--training-mode` switch (in PowerShell `-TrainingMode`) the three longest steps of the framework are installed in a **short version that runs in minutes** — with the same skill name and command, so the flow of the cycle does not change:

| Step | Full version | Training version |
|---|---|---|
| `/as-analyze` (`05`) | four parallel analyses, a fix loop of at most three iterations, with re-analysis | **two** analyses (`as-analyzer` on all five categories, next to it `as-analyzer-exec`), one decision about the suggestions, **one** fixing step **per target phase**, and if there was a fix, a short closing check on the fixed parts; whatever is still wrong after that is a `FAIL` |
| `/as-validate` (`07`) | a full round, a fix loop of at most three fix attempts, the test review (`as-test-reviewer`), trial deploy and dev deploy | **one full round, without a fix**: every validation test of the plan, the `validate_scan` point and one code review, the DoD, tasks and report gate; the test review, the trial deploy and the dev deploy are left out (in the step table of the report "skipped — training mode"); on a failure a failure description for the receiving phase |
| `/as-validate-quick-flow` | the same loop with the quick-flow inputs | the same single round, without a fix |

The plugin points run the same way; a fixable plugin item is not taken over by a loop, but by the single fixing step of the analysis, or by the failure description of the validation. The fix round after the dev test at the end of the cycle (`/as-merge` without a PR) also runs this single round: on a failure a failure description, and the manual return route comes.

**For practice only.** A training installation puts a **red warning** at the top of every cycle file (`specs/cycle-*/**/*.md`), of `specs/roadmap.md` and of `conventions.md` — the preview of GitHub, GitLab and VS Code shows the `> [!CAUTION]` block in red:

```markdown
> [!CAUTION]
> ❗ **TRAINING MODE — DO NOT USE IN PRODUCTION.** This file was made in a framework installed with `--training-mode`: the analysis and the validation are shortened, they run without a fix loop and a full review.
```

The block is put in by the phase-closing commit (`phase-commit.py`) and by the commits of the end of the cycle, in the project language, once into every file (a deleted block comes back at the next commit); the generated documentation (`docs-generated/`), `specs/test-conventions.md`, the code and the README get no mark. **The trace:** `"training_mode": true` in `alespec-install.json`, `(training mode)` at the end of the `/as-version` line, and in red `TRAINING MODE — DO NOT USE IN PRODUCTION. …` on the opening screen and in the summary of the installer.

**Only with an isolated cycle end.** `--training-mode` cannot be given with `--sdd-mode centralized` (`--training-mode only works with --sdd-mode isolated.`, `exit 2`, without writing). The switch alone does not make the installer non-interactive: `./install.sh --training-mode` asks for the folder, the platform, the two languages and the git provider the same way, only the cycle-end question is left out (isolated). The PR-based closing still works: in isolated mode, with the `PR submission: yes` answer of `/as-project-setup`, the end of the cycle submits a PR, which the project's own CI processes (see the example of the [quick start](quick-start.md#installation)).

**Back to the full version:** reinstall without the switch (`--force`) — the mode is not inherited. The installer then prints: `Training mode: OFF — …`; the warnings already at the top of the files stay (those files were made in training mode).

```bash
./install.sh --platform claude --prompt-lang en --project-lang en --path ~/training-project --training-mode
```

### The installed version: `alespec-install.json`

The installer writes an `alespec-install.json` into the platform's own folder (`.claude/`, `.cursor/`, `.codex/`, `.agents/`, `.github/`), rewritten at every installation — including the list of the framework's installed files (see below): the branch of the source repository (`branch`, `null` on a detached HEAD), its full commit (`commit`), whether the source had uncommitted changes (`dirty`), the version (`version`) and whether it is a release (`snapshot`): if the HEAD of the source stands exactly on a `v*` release tag and there are no uncommitted changes, `version` is the tag itself (`v1.0.0`), `snapshot: false`; every other installation is a snapshot (`snapshot: true`), and `version` is the `git describe` form measured from the nearest release (`v1.0.0-27-g350e898` — 27 commits after `v1.0.0`; next to it `base_version` and `commits_since`), without a reachable tag `untagged-<commit>` — so with a git source the version is never `null`, the time of the installation, the platform and the two languages, and the base of the documentation link (`docs_base_url`, `docs_ref`). With a source without git (e.g. a downloaded zip) `source: "no-git"`, and `version` comes from the `VERSION` file in the root of the source: the GitHub zip download and `git archive` fill it in with the `git describe` form (on a tag `v1.0.0`, after it `v1.0.0-27-g350e898`); if the file is not filled in (e.g. a hand-copied source), `version` is `unknown`, and the installer says so — never `null`. The local path of the source is not included. **One file per platform**, because in the same project the different agents can be installed from different versions. In its summary the installer prints the same line as `/as-version` (for a release e.g. `ale-spec v1.0.0 (main @ d5346ad) — installed 2026-10-07, claude, prompt: en, project: en`; for a snapshot `ale-spec v1.0.0+27 (snapshot, feature-x @ 350e898) — …`). The file is committed together with the platform folder, so every member of the team sees the same.

**The git provider** (`git_provider`: `github` · `gitlab` · `bitbucket-cloud` · `bitbucket-server` · `local`, after `project_lang`) is only in the file once it is decided — its absence means it is not decided yet, and `/as-project-setup` asks. On a reinstall without the switch the value is **inherited**: from the platform's own earlier registry, failing that from the project's other registries if they hold a single value (with contradicting values nothing is inherited, and one line warns). The summary then prints it marked "(kept from the previous installation)". For another value give `--git-provider`.

**The training mode** (`training_mode`: `true`) is only in the file in a training installation (see [Training mode](#training-mode---training-mode)); on a reinstall without the switch it disappears.

### Reinstalling: the file list, modified and conflicting files

**The file list.** `alespec-install.json` (`"schema": 2`) lists every framework file the installer wrote — the skills, the subagents, the scripts, the installed plugin code (`<platform-scripts-folder>/plugins/<code>/`), the blocks loaded on demand (`<platform folder>/alespec-blocks/`), the README of the `.alespec-*` folders, in centralized mode the `.ci/` entry points —, each with its sha256 (`files`), and the address of the source (`source_url`, from `git remote get-url origin`, without the user name and the password). The project's files (`.alespec-hooks/sandbox.sh`, the plugin instances of `.alespec-plugins/`, the secret and settings files) and the shared files (`.claude/settings.json`, `.gitignore` — the installer only merges its own lines into these) are not in it. **A third treatment — `.github/copilot/settings.json`:** the project's own file (like `.claude/settings.json` and `.gitignore`, the installer touches only its own keys), but the two keys of the framework (`model`, `effortLevel`) are marked in the registry (`copilot_settings`: `framework` — the framework value; `project` — the project deliberately kept its own, with the value written).

**On a reinstall** the installer first compares the files to install with the project and with every `alespec-install.json` of the project, and only writes afterwards:

* **an unchanged framework file** (its hash matches one of a registry): it is updated, without a question;
* **a framework file modified locally**: the installer prints the list and asks once — overwrite them all, keep them all (the other files are updated), or abort. Non-interactively it stops with the list without `--force` (`exit 1`); with `--force` it overwrites them, and the output lists them;
* **a conflicting file** (a file in one of the framework's places that the framework did not install, e.g. the project's own `as-reviewer.md`): the installer prints it and offers only skipping (the rest of the framework is installed, the output names the skipped files) or aborting; non-interactively it stops, and **`--force` does not overwrite it either**. If the platform has no registry, but five or more such files stand in the framework folders, the installer takes it not as a conflict but as an old installation (below);
* **a framework file removed from the source**: if unchanged, it is deleted (with its folder if that becomes empty), with a log line; if you modified it locally, it stays, and the output warns with an "orphaned" mark — the framework no longer tracks it.
* **a differing Copilot model** (the `model` / `effortLevel` key of `.github/copilot/settings.json` is not the framework value): the installer prints the current and the framework value, and asks — overwrite (recommended: the cost depends on it) or keep. Keeping is **lasting**: the registry marks it `project`, and a later reinstallation with `--force` does not overwrite it either, it only warns; it can be overwritten at the question or with the `--on-copilot-settings overwrite` switch. Non-interactively without `--force` it keeps it, unmarked; with `--force` it overwrites (printing the old value), except a `project` key.

**With an old installation without a file list** the installer cannot tell what you modified, so it stops. It has two forms:

* there is a registry, but it has no `"schema": 2` file list;
* there is no registry (an installation from before the registry), but at least five framework files stand in the framework folders of the platform (agents, skills, scripts) that no registry knows.

The installer prints the framework folders of the platform that you have to delete before installing again — the output starts with the full path of the project (`Project: …`) and lists the folders with full paths too; check that it points at the right project —, and warns: if the project's own skills or agents stand in these folders too, save them first. For Copilot the old skills stood in the `.github/instructions/as-*.instructions.md` files — it lists these by name, not the project's own instructions. If a framework folder belongs to another, installed platform too (the shared `.agents/skills/` folder of Codex and Antigravity), it does not list it for deletion, it only names it in one line. The project's files (`specs/`, `.alespec-*`) are untouched, and the installer writes nothing. `--uninstall` recognizes an old installation the same way: it does not say that there is nothing to remove, it prints the same folders.

**Several platforms in one project.** Several platforms can be installed into one project (e.g. Claude Code, then Antigravity, then Copilot): the first installation of the second platform does not report a conflict on the shared framework files (`.alespec-*/README.md`, `.ci/*.sh`), because the registries of the other platforms know them as the framework's. A shared framework file is always written by the latest installation, which also updates its hash in the registries of the other platforms; if its content changed by this (e.g. another `--ci-agent`, another project language), the output says so with one line per file.

**A project has one git provider:** the choice is written into the registry of every platform of the project (an earlier, different value is reported in one line: `<registry>: git_provider <old> → <new>`), a second platform inherits it without the switch, and a reinstall of any platform with `--git-provider` rewrites it for all of them. If `.ci/` is held by a centralized installation of another platform, an isolated installation stops without writing anything (`exit 2`) when its value differs from the provider wired into `.ci/`, or is `bitbucket-*` / `local` (the centralized path does not know these). The way out is a centralized reinstall with the current agent of `.ci/` — the error message prints the command —, or an isolated reinstall or the uninstall of the platform(s) holding `.ci/` (that removes `.ci/`).

**Uninstalling.** `./install.sh --uninstall --platform <name> --path <project>` (on Windows `.\install.ps1 -Uninstall -Platform <name> -Path <project>`): the unchanged framework files of the file list are deleted, together with their framework folders that become empty, and finally `alespec-install.json`. What stays, listed by the output: a framework file modified locally, a framework file that another platform tracks too, and the project's files (`.alespec-hooks/`, `.alespec-plugins/`, `.alespec-secrets/`, `.alespec-env/`, `.alespec-issues/`, `specs/`, `docs-generated/`). The framework's lines in `.gitignore` and `.claude/settings.json` (the read ban on the secrets) stay too, because they protect the remaining `.alespec-secrets/`. Interactively (without `--platform` and `--path`) the installer asks once after the list; non-interactively it runs without a confirmation. From `.github/copilot/settings.json` it removes only a key in the `framework` state that carries the recorded value (not a kept or a hand-edited project value); if the file becomes empty, it deletes it. The recorded git provider goes with the registry: the "not decided yet" state only comes back by uninstalling **every** platform of the project, because a reinstall inherits from a remaining platform's registry. A wrong value can always be fixed with the right `--git-provider`.

### The `.alespec-secrets/` and `.alespec-env/` folders, the agent's read ban

The installer creates a **`.alespec-secrets/`** folder with a `README.md` at the root of the target project (the README lists only the **names** of the variables, never a value), and writes the `.alespec-secrets/*` and `!.alespec-secrets/README.md` lines into the project's `.gitignore`. The folder holds the secrets of local runs (`NAME=value` lines, e.g. `local.env`); the framework's scripts read it as text. On **Claude Code** the installer adds the `Read(./.alespec-secrets/**)` and `Edit(./.alespec-secrets/**)` rules to the `permissions.deny` list of `.claude/settings.json` (it keeps the existing settings), so the agent cannot read the folder — the README included. On **other platforms** (Cursor, Copilot, Codex, Antigravity) the installer cannot write such a rule: the README says that the `.alespec-secrets/` path must be made unreadable for the agent in the platform's own settings. A reinstall does not overwrite an existing README or the secret files.

Next to it the installer also creates the **`.alespec-env/`** folder, with a `README.md`. This one is **tracked** (not gitignored): it holds the framework's machine-read, **non-secret** settings, in `NAME=value` lines — the trace of the last successful deploy (`deploy.env`: `DEPLOY_LAST_SUCCESS` — written by the green dev test of the end of the cycle, not by the dev deploy of the validation) and the target repo of the framework issue reports (`alespec-issue.env`: `ALESPEC_ISSUE_REPO`; its token, `ALESPEC_ISSUE_GITHUB_TOKEN`, belongs in `.alespec-secrets/alespec-issue.env`); its `local/` subfolder holds the per-machine state of the plugin instances (for example the port and the container name of `sonar-local`), and hides itself from git with its own `.gitignore`. The same loader reads both folders; if a name appears in several places, the order is: **the environment variable wins → `.alespec-secrets/` → `.alespec-env/`**. A credential (token, API key, password) never goes into `.alespec-env/`: the scripts warn if they see a `*_TOKEN`, `*_PASSWORD` or `*_KEY` (except `SONAR_PROJECT_KEY`) row there. Here also stands — if the project deliberately tracks a development / test key — the `secret-exceptions.txt` exception list (one `<path> # <reason>` per line): the secret protection only warns about a tracked private key on the list; the list is not a secret, the loader does not read it as a setting, and it has no effect on a file under `.alespec-secrets/`.

**The `.alespec-hooks/` folder — the project's hooks.** It is created in both modes, and it is **tracked**. The installer creates a single file in it, and only if it is missing: the **skeleton** of `sandbox.sh` — the trial deploy hook (`up` · `smoke` · `diag` · `down`), which the full validation round calls when the cycle affects the deployment. The skeleton returns `exit 3` ("not filled in") for every subcommand; the project setup (`/as-project-setup deploy`) drafts its content from the project's own deployment set. The installer **never overwrites or deletes** an existing hook (the output says "kept"). No secret goes here: the hook reads `.alespec-secrets/`. The details: [the trial deploy and the hook](conventions.md#the-trial-deploy-and-alespec-hookssandboxsh).

**The plugins: code and instance.** The *code* of a plugin comes from the framework's repository (`prompts/plugins/<code>/`) and is installed per platform next to the scripts: `<platform-scripts-folder>/plugins/<code>/` (for example `.claude/scripts/plugins/sonar-local/` — the `plugin.json`, the entry point of its type: `run.py`, `mcp.md` or `agent.md`, and, if it has one, `setup_plugin.md`). **By default `install.sh` installs the code of three plugins, without instances:** `sonar-local` (Sonar in the framework's local container), `mcp` and `agent`. A plugin's code is put in place only after a check (the data sheet, the entry point, the ban on internal imports) and a self-test; the self-test measures the code, not the machine — an environment fault (for example no `podman`) is only a warning line. **The registry:** its files are in the platform's file list, its name and version in the `plugins` field of `alespec-install.json` (`{name: version}`); a reinstall refreshes them, a removed plugin does not come back, and code that is no longer a factory plugin is deleted.

**More plugin code: `install-plugin.sh` / `install-plugin.ps1`** (in the root of the framework's repository). It installs code only, into **every** installed platform of the project; it creates no instance and writes no config. The framework has to be in the project first (`install.sh`), otherwise it stops. Without arguments it is **interactive**: it offers the last target folder (Enter accepts it), lists every factory plugin with its status (`installed (1.0.0)`, `installed (1.0.0, 1.1.0 available)`, per platform when there are several), and you tick the ones not installed yet by their number (`a` = all, Enter = continue, `q` = quit). Non-interactively: `./install-plugin.sh semgrep webhook --path <project>`; the list without a selection: `--list`; removing code: `--uninstall <code>` (it lists the instances built on it and keeps them); help: `--help` (in PowerShell `-List`, `-Help`). Plugins come only from the framework's repository, there is no other source. The 12 factory plugins: `sonar-local`, `sonar-remote`, `command`, `semgrep`, `gitleaks`, `trivy-fs`, `zap`, `mcp`, `agent`, `webhook`, `jira` and `testmo` ([Plugins — the factory plugins](plugins.md#factory-plugins)); their instances can be bound to any anchor of the phases, all 35 anchors of the catalogue run ([the anchor reference](plugins.md#point-reference)). After an install the next step is the instance: `/as-project-setup plugins`.

**The instance belongs to the project: `.alespec-plugins/<NN>-<name>/`.** An instance is a configured, bound run of installed code (`config.json`, for an `mcp` / `agent` instance with an `instructions.md` next to it): tracked, shared across the platforms, and only `/as-project-setup` creates, configures, enables and disables, or deletes it — the project setup creates the `01-sonar-local` instance without asking. The installer neither writes nor overwrites the folder (if it exists, it puts a generated README into it); uninstalling keeps it.

**The three plugin subagents.** The instances of the `agent` plugin are run by three pre-installed, read-only subagents: `as-plugin-agent-low`, `as-plugin-agent-medium` and `as-plugin-agent-high`. The framework installer puts them next to the other subagents on every platform; their task is the same, only their model and effort differ — given by one own row each per platform in `models.json`, as for the other subagents ([Model selection](model-selection.md)). An `agent` instance chooses only the level in its config (`"subagent": "low" | "medium" | "high"`). The details: [Plugins](plugins.md#install).

**The `.alespec-requests/` folder** is for the change requests of `conventions.md`: a phase writes a longer request affecting the project convention here (`conventions-NN.md`) when it may not touch the file itself, and `/as-project-setup request: <file>` processes it (and deletes the processed file). The proposal of `/as-project-setup` waiting for approval stands here too (`conventions-pending.md`): until the approval `conventions.md` does not change, the entry of the phases signals that a proposal is waiting, and after the approval `/as-project-setup` deletes it. The installer creates it and writes into `.gitignore`: `.alespec-requests/*`, `!.alespec-requests/README.md` — the requests do not go into the repository, only the README.

**The documentation in the project: `.alespec-docs/`.** The installer also writes the framework's user documentation (the `docs/<project-lang>/` tree) into the `.alespec-docs/` folder of the project, as a shared framework file of every platform: the start file is `00-START-HERE.md` (hu: `00-KEZDD-ITT.md`, with the installed version), the page index is `README.md`; the "back to the main page" link points to the start file, the other links leaving the folder point to the online address of the installed version, the image is copied into the folder. Every install refreshes it, `--uninstall` removes it; gitignored — the installer adds it to `.gitignore` (`.alespec-docs/*`), the developer and `/as-help` read the local, installed folder; do not edit it. In a fresh clone (or in the worktree of a parallel cycle, which `worktree-setup.py` supplies) the reinstall creates the folder; while it is missing, `/as-help` says so and gives the reinstall command. `.alespec-docs/README.md` is the page index, not a generated README describing the folder: the start file describes the folder.

**The README of every `.alespec-*` folder belongs to the framework.** In the root of `.alespec-env/`, `.alespec-secrets/`, `.alespec-hooks/`, `.alespec-tls/`, `.alespec-requests/` and — once they exist — `.alespec-issues/` and `.alespec-plugins/` a short `README.md` says what is in the folder, who writes it, whether it is tracked, and what must not go into it. This file is **generated** and stands in the framework's file list: the installer updates it on every run (the output says "refreshed" if its content changed), and its first line says so — your own notes belong into another file. If you modified it locally, the installer stops and asks whether to overwrite it (non-interactively it stops without `--force`). The installer does not touch the other files of the folders.

**The `.alespec-tls/` folder — local certificates.** The installer creates it and adds it to `.gitignore` (`.alespec-tls/*` + `!.alespec-tls/README.md`): `local-tls.py` generates the local CA and the server certificates for the local tests running on HTTPS into it, per run. Its contents do not go into the repo; only the README is tracked.

## Supported platforms and agents:
The framework can set up the environment for five popular developer platforms:
1. **Google Antigravity CLI:**
   * Creates the `.agents/` configuration folder in the project root.
   * Installs the agents into the `.agents/agents/<name>/agent.md` folder structure (YAML frontmatter + the prompt), and the skills into the `.agents/skills/as-<name>/SKILL.md` directory. For old CLIs before `agy` 1.2.11 the **deprecated** `antigravity-legacy` row writes `agent.json` — a newer CLI does not load it, so it can only be chosen with a confirmation (non-interactively `--platform antigravity-legacy --force`). Details: [Agent-specific integration](platform-integration.md).
   * **Selectable as a CI agent** (`--ci-agent antigravity`): in centralized SDD `.ci/ci-run-skill.sh` calls `agy -p`, with a rule list merged into the runner's `settings.json` (or with `--ci-agent-permissions skip`). The authentication (`GEMINI_API_KEY` or a token file), installing on the runner and the measured limits: [CICD](centralized-ci.md).
2. **Claude Code:**
   * Creates the `.claude/` configuration folder in the project root.
   * Copies the agents in `.claude/agents/<name>.md` (Markdown) format, and the skills under `.claude/skills/as-<name>/SKILL.md`.
3. **Cursor (Agent CLI):**
   * Creates the `.cursor/` configuration folder in the project root.
   * Copies the subagents in `.cursor/agents/<name>.md` (Markdown) format (the read-only agents get `readonly: true`), and the skills under `.cursor/skills/as-<name>/SKILL.md`.
   * It compares the named model identifiers (the `cursor` block of `models.json`, e.g. the `claude-opus-5-5-high` of `as-analyzer`) with the list of `cursor-agent --list-models`: if an identifier is not in it, it warns — Cursor would silently pick another model. If the CLI is not available or not logged in, it only writes a note that the check was skipped ([Model selection](model-selection.md)).
4. **GitHub Copilot (CLI & IDE):**
   * Creates the `.github/` configuration folder in the project root.
   * Copies the agents as `.github/agents/<name>.agent.md` files, and the skills under `.github/skills/as-<name>/SKILL.md` (Copilot loads the body of a skill only when it is invoked).
   * At the end it checks with the output of `copilot instruction list` that no framework file is loaded statically: if one is, it warns loudly; if the CLI is not available, it only writes a note that the check was skipped ([Platform integration](platform-integration.md#github-copilot-cli-and-vs-code)).
   * It merges the base of the session into the `.github/copilot/settings.json` of the repository (`model: claude-haiku-5.5`, `effortLevel: medium`; the other keys of the file stay; on a differing existing value it asks, see above), and writes `phase-effort.json` beside the scripts (the effort per phase and the model of the session — the closing message gives the restart line from it). Copilot reads `settings.json` only in a **trusted** repository.
5. **Codex CLI:**
   * Creates the subagents as `.codex/agents/<name>.toml` **TOML** files (with native `model` + `model_reasoning_effort` fields; the read-only agents get `sandbox_mode = "read-only"`).
   * Places the skills under `.agents/skills/as-<name>/SKILL.md` — Codex reads project-level skills from there. Codex invokes a skill as `$as-<name>` (not with `/as-<name>`); the installed texts show this form.
   * ⚠️ **Caution:** Codex and Antigravity use a **shared** `.agents/skills/` folder, so only one of the two can be installed into a given project. The installer warns and asks if the other one is already present. If you continue anyway, the overwritten `.agents/skills/` paths leave the file list of the other platform: its uninstall does not delete them, its `/as-version --verify` shows them as missing, and its own reinstall brings back its own version. The message of an old installation without a registry does not list the shared folder of the other, installed platform for deletion, it only names it.

## Language settings — two independent axes

The framework knows **two mutually independent** language settings. They are not the same thing, and they **do not have to match**:

| Setting | What it determines | Default |
|---|---|---|
| **Language of the prompts** | The language of the **instructions the agent reads** (the language of the `skills-*` / `agents-*` / `shared-*` tree). It does not affect your documents. | **English** |
| **Language of the project** | The language the **agent writes in**: `spec.md`, `plan.md`, `tasks.md`, `conventions.md`, reports, `docs-generated/` — and the language it **answers you** in, in the chat. | **Magyar** |

**The four combinations:**

| Prompt | Project | When this is the right one |
|---|---|---|
| **EN** | **HU** | *The default.* Hungarian team, Hungarian deliverable documentation — but the agent gets English instructions, which are cheaper in tokens and which weaker/cheaper models follow more accurately. |
| HU | HU | If you want to read/maintain the prompt text in Hungarian too. |
| EN | EN | International project. |
| HU | EN | Rare, but valid: Hungarian maintainer, English deliverable. |

**Both are decided at install time and are WIRED IN to the installed prompts.** **No language field of any kind is written into the project** — neither into `conventions.md` nor anywhere else — therefore:

- afterwards it can be changed **only by reinstalling**;
- for an existing project there is **no migration to do**: until you reinstall, everything stays as it was;
- the installer's **closing summary prints both languages** — this is the only place where you are confronted with your choice.

> **The main risk: language bleed.** With English instructions + a Hungarian project, the model (especially a weaker one) tends to bleed English words into the Hungarian document, or to write the whole artifact in English. The main weapon against this is the **`output-language` block**: at the very beginning of every skill and every agent — right after the H1 — a block is inserted which states, **in the language of the project**, what has to be written in that language (artifacts, sentences addressed to the user), what stays English (identifiers, file names, commands, rule IDs), and that **mixing is a defect to be fixed**. A rule phrased in the target language is at once an instruction and a linguistic anchor — it measurably holds better than a "write in Hungarian" phrased in English.

> **The gate scripts follow the language of the project too.** The deterministic gates (report gate, DoD check, round log, analyze gate, the test register gate) do not match on hardcoded Hungarian text: the installer writes the dictionary of the chosen project language next to the scripts (`lang-keys.json`; plugins are entirely in English — the model passes their texts on to the user in the language of the project), and the scripts take the section titles, field names and status values from it. So what they *search for* and what they *write* into the artifact is in the language of the project — and so are their **console messages** (errors, warnings, summaries, the `--help` and the CI log lines): the dictionary holds the messages too. Their input, on the other hand, is **language-independent**: they accept the forms of both languages, so a project that started in Hungarian does not fall out after an English reinstall.

## How can it be used?
After installation the given platform reads the definitions copied into the project automatically:
* **Google Antigravity CLI / Claude Code / Cursor Agent CLI / Codex CLI:** Start the CLI in the folder of the target project (with the `agent` command in the case of Cursor). In the chat interface you can bring up the list of skills by pressing the `/` (slash) character. Every skill appears uniformly under the name `alespec - <phase>: <description>`, so you can see the order and purpose of the SDD steps immediately. To start, invoke the `as-project-setup` skill! (In Codex you can list/switch between subagents with the `/agent` command.)
* **GitHub Copilot:** In the Copilot Chat window or in the Copilot CLI you can invoke the skill of the desired phase directly with the `/` character (e.g. `/as-project-setup`).

---
