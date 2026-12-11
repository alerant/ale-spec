# Agent-specific integration

← [Back to the main page](../../README.md) · [Page index](README.md)

`prompts/skills-hu/` and `prompts/agents-hu/` are the **single source of truth**. The various agents look for the skills / subagents in different places:

| Agent | Location of the skills | Location of the subagents |
|---|---|---|
| Claude Code | `~/.claude/skills/as-{skill_name}/SKILL.md` or `.claude/skills/…` | `~/.claude/agents/` or `.claude/agents/` |
| Cursor (Agent CLI) | `.cursor/skills/as-{skill_name}/SKILL.md` | `.cursor/agents/{agent_name}.md` |
| Antigravity (`agy` 1.2.11 or newer) | `.agents/skills/as-{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.md` |
| Antigravity — legacy, before `agy` 1.2.11 (deprecated) | `.agents/skills/as-{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.json` |
| GitHub Copilot | `.github/skills/as-{skill_name}/SKILL.md` | `.github/agents/{agent_name}.agent.md` |
| Codex CLI | `.agents/skills/as-{skill_name}/SKILL.md` (shared with Antigravity) | `.codex/agents/{agent_name}.toml` |

The names of both the skills and the subagents carry the `as-` prefix (`as-write-spec`, `as-reviewer` …), so they do not clash with the project's own skills and agents.

**The blocks loaded on demand** are installed into the `alespec-blocks/` subfolder of the platform's own folder (`.claude/alespec-blocks/`, `.cursor/alespec-blocks/`, `.agents/alespec-blocks/`, `.codex/alespec-blocks/`, `.github/alespec-blocks/`): the rarely needed rules of the spec and plan writing (fix mode, a bugfix cycle, a drift, the quality check before closing), which the skill reads only when the triggering event happens. They are framework files — every installation refreshes them, do not edit them.

**The call pattern (`argument-hint`).** Claude Code and GitHub Copilot show, while the command is typed, what argument the skill expects (e.g. `/as-analyze` → `input: @specs/cycle-NN-<name>`): this is the `argument-hint` field of the skill's frontmatter, in the language of the project. The skill loader of Cursor Agent, the Codex CLI and Antigravity do not read this field, so the installer does not write it there.

To set up the integrations, run the [`install.sh`](../../install.sh) or the [`install.ps1`](../../install.ps1) script:
* **Linux/macOS:**
  ```bash
  chmod +x install.sh
  ./install.sh
  ```
* **Windows (PowerShell):**
  ```powershell
  .\install.ps1
  ```

The installation needs Python 3.9 or newer (the other tools — git, the agent and provider CLIs, the container runtime, the export tools — the installer only checks and warns about: [Prerequisites](installation.md#prerequisites)); on Windows the installer picks the first suitable one of `py -3`, `python`, `python3`, and writes the script calls into the installed skills and agents with that command (details: [Installation](installation.md)).

## A platform limitation: running commands in the subagents

**The subagents cannot run commands everywhere.** The reason is not the tool declaration (in the `tools` list of the Antigravity agent, `run_command` is there for `as-test-runner`, `as-reviewer`, `as-implement-fixer`, `as-review-fixer` and `as-doc-sync-planner`), but the **approval**: a subagent cannot show a permission prompt to the user, so every command that is not auto-approved fails. On Antigravity we saw this as confirmed behaviour.

| Who runs a command | Where it runs | Is it affected by the limitation |
|---|---|---|
| `run-tests.py`, `round-log.py`, the gates, `git-preflight.py` (the pre-branching check of `00`/`01`, with a `git fetch`), `cycle-open.py` (the cycle number and the branch opening: `git ls-remote`, `git switch -c`; before the branch opening, measuring and removing an orphan cycle folder — the gitignored run output of the cycle of another branch: `git status`, `git ls-files -o -i`), `cycle-renumber.py` (a cycle before the running one: `git switch`, `git mv`, `git commit`, `git branch -m`, `git -C` for a branch in a worktree; no push — the skill gives the commands of the pushed branches, with approval), `phase-commit.py` (closing a phase: `git add`, `git commit`; on the small-change path the fast-forward merge too: `git merge --ff-only`, `git branch -d`), `small-change-check.py` (the size guard of the small-change path: `git diff --numstat`, `git ls-files`), `external-review-check.py` (the external review of the spec and the plan: `gh pr view`, `gh api`, `glab api`, `git fetch`; at the closing of the round the merge of the PR — `gh pr merge` / `glab mr merge` —, `git switch`, `git merge --ff-only`, on a rejection `git checkout`, on both the deletion of the review branch: `git branch -D`, `git push --delete`; `phase-commit.py` also calls it before the closing commit of a phase) | the **main agent** (the skill itself) | no — with the main agent the approval works |
| the `as-test-runner` subagent | a subagent | **yes** — the fallback branch may be disabled |
| the `[CHECK]` runs of `as-implement-fixer` / `as-review-fixer` | a subagent | **yes** — the fix is made, but the verification is left out |
| the diff of the `as-reviewer` | a subagent | **yes** — which is why the diff is written into a file by a script (`review-diff.py`, run by the main agent), and the orchestrator hands over its path as an input |

**Two solutions, complementing each other:**

1. **Architectural (this is the default).** Every important run of 07 happens in the **main agent**, with scripts — that is why the `### Machine-readable run table` of `plan.md` became mandatory, and why only the `as-test-runner` is a fallback. Where a subagent is blocked after all, the **blocked-run contract** takes effect: the agent returns with a `## Run blocked` section, and it **never invents a result** — and the caller then runs the script itself. If the machine-readable table is missing too AND the subagent is blocked, the phase is a **STOP + human**, not a PASS.
2. **Platform-side (optional).** If the agent tool knows an auto-run allowlist, add the framework's scripts and the project's test commands to it (e.g. `python3 .agents/scripts/*`, `npm test`, `npx playwright`, `git diff`; if the installer chose a command other than `python3`, add the scripts with the chosen command, e.g. `py -3 .claude/scripts/*` — see [Installation](installation.md)) — with that the subagents can run things too, and the fallback branch is restored. Free text coming from an agent or from a repo file is never a command-line argument of a framework script: the main agent writes it into a file and passes the path (e.g. `round-log.py close --findings-file`, `fix --items-file`) — so the command line stays short and predictable, and a backtick, `$` or quote in the text cannot break it.

> **Why we do not "generously" let a blocked subagent carry on:** an `as-test-runner` that cannot run anything but still reports would give a false `43 passed` — out of which 07 makes an automatic `Done` status and a commit. That is why the blocked-run contract explicitly forbids inventing a result, and stops the phase instead.

---

<a id="mcp-servers"></a>

## MCP servers for the plugins

The instances of the plugins of the `mcp` type call the tools of an MCP server: for example, a `knowledge-base` instance reads the company knowledge base and the pages given for the cycle at the source anchors, and reviews against the company standards at `validate_scan` ([Plugins — `knowledge-base`](plugins.md#knowledge-base)), and an instance of the general `mcp` does any other MCP task ([Plugins — `mcp`](plugins.md#mcp)). The framework neither installs nor starts the server: the project adds it in the platform's own MCP settings.

* **Claude Code:** the server — for example the Atlassian MCP server — goes into `.mcp.json` in the project root (or into the user settings); then the session must be restarted, because a running session does not see the new server.
* **The other platforms:** into the platform's own MCP settings, as the platform describes; then a new session is needed too.

**Sign in once, with your own account.** The Atlassian MCP server needs no token: the developer signs in on it once with their own account (OAuth). Nothing goes into `.alespec-secrets/`, nor into the config. Because the login is personal, it does not exist in CI: such an instance has `skip_in_ci: true`, and it is `SKIPPED` in a CI run.

**The main model calls it, not a subagent.** The readers of the source anchors and the review run with the session's model: the anchor runner stops ("CALL NEEDED …"), the main agent calls the MCP tools, then continues with the printed `--resume` command. So it does not matter whether a platform's subagents see the MCP servers (the Antigravity agents, for example, do not — see below); the server must be visible in the main session. Whether it is, and whether the instance's tools are there, is measured by the instance's `check`: `./alespec plugin update <instance>`.

**The non-interactive model call of `./alespec`.** `./alespec plugin setup` calls the project's default agent in the background ([Installation](installation.md)), with the platform's `ci_agent` model, after the pattern of the CI runner: `claude -p … --permission-mode acceptEdits --allowedTools Read,Write,Edit,Glob,Grep`; `codex exec --sandbox workspace-write --skip-git-repo-check -C <project> [-m] [-c model_reasoning_effort="…"]`; `copilot -p … --allow-all-tools`; `cursor-agent -p … --force`; `agy -p … --output-format stream-json`. **The exit code is not a verdict** (`cursor-agent` may exit with `exit 0` even after an authentication error): the model writes a file (`.alespec-requests/agent-<task>.json`), and the engine measures it against its own schema; a wrong or missing file → one retry, then the fallback. The log of the call: `.alespec-requests/agent-call.log`. **The tool list** (the `tools` field of a `knowledge-base` / `mcp` instance) comes from the model only where the background session sees the project's MCP servers — measured on 2026-12-07, with a server put into the project's own config: **Claude Code** (`.mcp.json`) and **Antigravity** (`.agents/mcp_config.json`) see it; **Codex** (`codex exec`) sees no server at all; **Copilot** only the user-level servers, not the project file's; **Cursor** could not be measured (not logged in). Where it does not see them, the tools are given by hand.

---

## Antigravity CLI (Google DeepMind)

If you use the **Antigravity** agent to run the development cycles, the script above prepares the local working environment automatically:
1. It creates the `.agents/skills/` directory and copies the `SKILL.md` of each phase into it.
2. It creates the `.agents/agents/<name>/agent.md` agent definitions (YAML frontmatter + the prompt body), directly from the `prompts/agents-<lang>/<name>.md` source — the same one the agents of the other platforms are built from.

**Two installer rows, by CLI version.** `agy` loads the project's agents under `.agents/agents/` in **Markdown** format (`agent.md`); the old `agent.json` it measurably does **not** load (2026-10-06, `agy` 1.3.0). According to the changelog the Markdown format appeared in 1.1.6, and loading the project agents was fixed in 1.2.11 — we did not measure on a version around 1.2.11, the boundary relies on the changelog. So the installer offers two rows:

| Row | Platform key | Agent format | When |
|---|---|---|---|
| Google Antigravity CLI (agy 1.2.11 or newer) | `antigravity` | `.agents/agents/<name>/agent.md` | the default |
| Google Antigravity CLI — legacy (deprecated) | `antigravity-legacy` | `.agents/agents/<name>/agent.json` | only for a CLI before 1.2.11 |

When the legacy row is chosen, the installer warns and asks for confirmation; non-interactively (`--platform antigravity-legacy`) it installs only with `--force`. **If a newer CLI gets the `agent.json`,** the subagents cannot be invoked, and the agent of the calling skill rewrites their prompt itself — measured: an 8 KB excerpt instead of a 77 KB prompt, without most of the rules. That is why the skills do not improvise in this case: if the platform does not know the subagent's name, the run stops and asks for a reinstall.

**The frontmatter of `agent.md`** (written by the installer, do not edit it by hand):
* `name`, `description` (in the project language), `model` — the tier from `models.json` (`pro` / `flash` / `inherit`); with `@inherit` the field is left out;
* `tools` — the tools of the source frontmatter translated to Antigravity tool names: `Read` → `view_file`, `list_dir` · `Grep` → `grep_search` · `Glob` → `find_by_name` · `Bash` → `run_command` · `Edit` → `replace_file_content` · `Write` → `write_to_file`. Only a name the platform resolves may go here: with an unknown name the agent does not even start (*"unknown component: tool … not found in registry"*), so for an unknown source tool the installation stops with an error;
* `inheritCustomizations: false`, `inheritMcp: false` — the agent sees no skill catalogue and no MCP server (the fixer agents must not read phase skills); the plugins' MCP calls are not affected, because the main agent makes them ([MCP servers for the plugins](#mcp-servers));
* `hidden: false` — a `hidden: true` agent is left out of the calling agent's subagent list, and the orchestrator of the skill then does not see it.

Effort has no field: the recommended model and effort stand in a visible block at the top of the body.

> **As a CI agent: the `agy` CLI (`--ci-agent antigravity`).** On the centralized route the own `antigravity` branch of `ci-run-skill.sh` runs `agy -p "<skill call>" --output-format stream-json --model <model>` (the model from the `antigravity.ci_agent` key of `models.json`). Its measured properties (2026-10-06–10, `agy` 1.3.0–1.3.3): it runs even without a display, a TTY or standard input, the slash command and the skill expand, the subagents start from the installed `agent.md`; `stream-json` gives the tool calls step by step, the closing `result` event gives the status and the `denied_actions` array. **The exit code is not a verdict:** a tool call without permission is skipped next to `exit 0` and `"status":"SUCCESS"`, only `denied_actions` shows it (the CI branch then stops); `"status":"ERROR"` has come with `exit 0` too; a provider error during the run (`402`, `429`, `503`) is `exit 3` and an `AGY_ERROR` line on stderr (with a `retryable` field); an invalid model is `exit 1`. **The permissions** live in the runner's user `settings.json` (the CLI does not read project-level permissions from the repository): `command(<prefix>)` is a word-wise prefix, without wildcards — a script can be narrowed by its full command prefix, a bare interpreter (`python3`) would allow arbitrary code; in a compound command (`&&`, `||`, `|`) every part needs a rule, the `cd` part is not matched; `write_file(<folder>)` is a folder prefix; **redirection into a file** (`>`, heredoc) is not allowed by a prefix rule (redirection to `/dev/null` and `2>&1` is); `command(*)`, however, allows **every** command, redirection into a file and `$(…)` included, and a `write_file(<folder>)` next to it does not restrict shell writes; the `"toolPermission": "always-proceed"` value of `settings.json` allows everything, like `--dangerously-skip-permissions` (measured 2026-10-10, `agy` 1.3.3). The authentication (`GEMINI_API_KEY` + `modelProvider`, or a token file), the rule list and troubleshooting: [CICD](centralized-ci.md). The **IDE binary** (`antigravity chat`, 1.107.0) opens a GUI chat session and cannot be used in CI — the "no headless mode" measurement of 2026-09-22 concerned that. **This does not affect local use:** in the interactive Antigravity interface every phase of the framework runs.

### The planning and logging process (Planning Mode)
The agent logs in its own internal application folder (`~/.gemini/antigravity-cli/brain/`), so these files do not pollute the project's Git repository:
* **Planning stage:** the `implementation_plan.md` plan file, awaiting approval.
* **Execution stage:** the `task.md` to-do list.
* **Validation stage:** the `walkthrough.md` summary.

### Handling permissions (Permissions)
* **File modifications:** allowed inside the Trusted Workspace.
* **External commands:** they require manual confirmation before running (`Ask` mode).
* **Delegation:** `/permissions` or `/config` (Allow), `--dangerously-skip-permissions` (per session), or `~/.gemini/antigravity-cli/settings.json` (global).

### Starting the skills and agents (using the TUI)
After the integration script has run, you can start the skills of the individual phases in two ways in the Antigravity interface:
* **Slash commands:** every loaded skill automatically becomes a unique slash command in the prompt. The name of the command comes from the `name` field given in the frontmatter of `SKILL.md` (without the serial number). For example, to start phase 05, simply type:
  ```
  /as-analyze
  ```
* **An interactive selection menu:** by typing the `/skill` (or `/skills`) command, a visual menu pops up in the terminal, from which you can select the desired phase with the arrows (`↑/↓`) and bring it to life with the `enter` key.
* **Listing the custom agents:** with the `/agens` (or `/agent`) command you can view the registered, individually configured subagents.

## Codex CLI (OpenAI)

If you use the **Codex CLI**, the installer works into two different places, because Codex expects the agents and the skills in a different format/location:

1. **Subagents → `.codex/agents/<name>.toml`.** Codex subagents are **TOML** files (not markdown). The installer automatically translates the markdown agent definitions into TOML, and fills in:
   * `name`, `description` (from the agent's `role`), `developer_instructions` (the full agent prompt);
   * `model` and `model_reasoning_effort` — these **take effect natively** (the value given in the file takes precedence over the spawn/`[agents]` default/parent value);
   * `sandbox_mode = "read-only"` for the read-only agents (`as-analyzer`, `as-researcher`, `as-doc-sync-planner`).
   * During a run the subagents can be listed with the `/agent` command, and you can switch between them.
2. **Skills → `.agents/skills/as-<name>/SKILL.md`.** Codex reads the **project-level** skills from the `.agents/skills/` folder (`.codex/skills` is only a legacy, user-level location — it is not found at project level). **Codex invokes a skill with `$`**: `$as-analyze` (typing `$as-` makes the interface offer the skills). Codex takes the `/as-analyze` form for an unknown command ("Unrecognized command") — measured, `codex-cli` 0.147.0, in an interactive session. That is why in a Codex installation the text of the skills and the subagents, and the next step printed by the scripts, use the `$as-…` form; the rest of the documentation shows the `/as-…` form of the other platforms.

> ⚠️ **Codex ↔ Antigravity mutual exclusion.** The `.agents/skills/` folder is used by **both Codex AND Antigravity**, so in practice only one of the two can be installed into a given project. The installer watches for this: it warns you in advance when the platform is selected, and if the other platform is already present (`.codex/agents/` ↔ `.agents/agents/`), it asks before the installation whether you want to continue. If you do, the overwritten `.agents/skills/` paths leave the file list (`alespec-install.json`) of the other platform: its uninstall does not delete them, its `/as-version --verify` shows them as missing, and its own reinstall brings back its own version.

---

## GitHub Copilot (CLI and VS Code)

If you use **GitHub Copilot**, the installer writes the skills and the subagents into separate places:

1. **Skills → `.github/skills/as-<name>/SKILL.md`.** Copilot indexes the skill folder only by its description (`description`), and loads the body of a skill when you invoke it. The invocation name is the `name` field of the skill's frontmatter (e.g. `/as-write-spec`); the folder name does not matter. The invocation is `/as-…` — in the CLI and in VS Code Chat alike.
2. **Subagents → `.github/agents/<name>.agent.md`.** A skill starts a subagent by its name (e.g. `as-researcher`). The frontmatter carries only the keys Copilot knows (`name`, `description`, `tools`, `model`, `reasoning-effort`): the installer leaves out the framework's own bookkeeping fields (`role`, `called_by`, `inputs`, `outputs`, `shared`), because the CLI warns about an unknown key at every agent start.

**Models.** Copilot does **not** honour the `model` field of a `SKILL.md`: a phase skill runs on the model of the session (`--model`, `/model`). The `model` field of an `.agent.md`, however, takes effect — the subagents run on the model given in the `copilot` block of `models.json`. **The model and effort of the session** therefore come from the `.github/copilot/settings.json` of the repository (`model`, `effortLevel` — the installer writes them unless the project carries other values; Copilot reads it only in a trusted repository), the effort of an agent from the `reasoning-effort:` key of the `.agent.md`. **At a phase change**, if the next phase asks for another effort (the spec and plan writing `high`, the rest `medium`), the closing message gives the restart line instead of `/clear`: `copilot --model <model> --reasoning-effort <level>`, then the command. Details: [Model and effort selection](model-selection.md).

> ⚠️ **Copilot also reads the skill folders of other platforms** (`.claude/skills/`, `.agents/skills/`). If the same skill name also exists under `.github/skills/`, the Copilot installation wins. But if only another platform (Claude Code, Codex, Antigravity) is installed in the project, Copilot picks up that platform's skills — with a different scripts folder and without the Copilot agents. **Copilot needs the Copilot installation**; installing another platform does not replace it, and the framework does not check this.

> ⚠️ **VS Code Copilot Chat:** the skills need a VS Code that knows the `.github/skills/` folder (measured: 1.138 offers the skills, 1.108 does not, and no setting turns them on). The framework provides no fallback layout for older VS Code versions.

---
