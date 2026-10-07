# Agent-specific integration

← [Back to the main page](../../README.md) · [Page index](README.md)

`prompts/skills-hu/` and `prompts/agents-hu/` are the **single source of truth**. The various agents look for the skills / subagents in different places:

| Agent | Location of the skills | Location of the subagents |
|---|---|---|
| Claude Code | `~/.claude/skills/as-{skill_name}/SKILL.md` or `.claude/skills/…` | `~/.claude/agents/` or `.claude/agents/` |
| Cursor (Agent CLI) | `.cursor/skills/as-{skill_name}/SKILL.md` | `.cursor/agents/{agent_name}.md` |
| Antigravity (`agy` 1.2.11 or newer) | `.agents/skills/{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.md` |
| Antigravity — legacy, before `agy` 1.2.11 (deprecated) | `.agents/skills/{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.json` |
| GitHub Copilot | `.github/skills/as-{skill_name}/SKILL.md` | `.github/agents/{agent_name}.agent.md` |
| Codex CLI | `.agents/skills/as-{skill_name}/SKILL.md` (shared with Antigravity) | `.codex/agents/{agent_name}.toml` |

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

## 18.0 A platform limitation: running commands in the subagents (EX1)

**The subagents cannot run commands everywhere.** The reason is not the tool declaration (in the `tools` list of the Antigravity agent, `run_command` is there for `test-runner`, `reviewer`, `implement-fixer`, `review-fixer` and `doc-sync-planner`), but the **approval**: a subagent cannot show a permission prompt to the user, so every command that is not auto-approved fails. On Antigravity we saw this as confirmed behaviour.

| Who runs a command | Where it runs | Is it affected by EX1 |
|---|---|---|
| `run-tests.py`, `round-log.py`, the gates | the **main agent** (the skill itself) | no — with the main agent the approval works |
| the `test-runner` subagent | a subagent | **yes** — the fallback branch may be disabled |
| the `[CHECK]` runs of `implement-fixer` / `review-fixer` | a subagent | **yes** — the fix is made, but the verification is left out |
| the `git diff` of the `reviewer` | a subagent | **yes** — which is why the diff is handed over by the orchestrator as an input |

**Two solutions, complementing each other:**

1. **Architectural (this is the default).** Every important run of 07 happens in the **main agent**, with scripts — that is why the `### Machine-readable run table` (TP4) of `plan.md` became mandatory, and why only the `test-runner` is a fallback. Where a subagent is blocked after all, the **EX1 contract** takes effect: the agent returns with a `## Run blocked (EX1)` section, and it **never invents a result** — and the caller then runs the script itself. If the machine-readable table is missing too AND the subagent is blocked, the phase is a **STOP + human**, not a PASS.
2. **Platform-side (optional).** If the agent tool knows an auto-run allowlist, add the framework's scripts and the project's test commands to it (e.g. `python3 .agents/scripts/*`, `npm test`, `npx playwright`, `git diff`) — with that the subagents can run things too, and the fallback branch is restored.

> **Why we do not "generously" let a blocked subagent carry on:** a `test-runner` that cannot run anything but still reports would give a false `43 passed` — out of which 07 makes an automatic `Done` status and a commit. That is why EX1 explicitly forbids inventing a result, and stops the phase instead.

---

## 18.1 Antigravity CLI (Google DeepMind)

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
* `inheritCustomizations: false`, `inheritMcp: false` — the agent sees no skill catalogue and no MCP server (the fixer agents must not read phase skills);
* `hidden: false` — a `hidden: true` agent is left out of the calling agent's subagent list, and the orchestrator of the skill then does not see it.

Effort has no field: the recommended model and effort stand in a visible block at the top of the body.

> **🔴 Antigravity is not wired in as a CI agent.** The measurement of 2026-09-22 (*"no headless mode"*) concerned the **IDE binary** (`antigravity` 1.107.0): `antigravity chat "<prompt>"` **opens a GUI chat session** and does not run on a CI runner without a display. The **`agy` CLI does have a headless mode** — measured on 2026-10-06 (`agy` 1.3.0): `agy -p "<prompt>" --output-format json` runs even without a display, a TTY or standard input; with an invalid model it exits `1`; with a tool lacking permission, however, it exits `0`, the action is skipped, and only a warning shows it (so the agent's exit code is not a verdict in CI either). The CI entry points (`ci-run-skill.sh`) do not handle this route yet, and its authentication on a CI runner was not measured, so the installer still rejects `--ci-agent antigravity`, and `ci-run-skill.sh --selftest` stops with `exit 2`. In such a project the `command` branch is the right choice (the platform's own event-driven PR integration, or a command of your own — even an `agy -p` call, as an untested option). **This does not affect local use:** in the interactive Antigravity interface every phase of the framework runs.

### 18.1.1 The planning and logging process (Planning Mode)
The agent logs in its own internal application folder (`~/.gemini/antigravity-cli/brain/`), so these files do not pollute the project's Git repository:
* **Planning stage:** the `implementation_plan.md` plan file, awaiting approval.
* **Execution stage:** the `task.md` to-do list.
* **Validation stage:** the `walkthrough.md` summary.

### 18.1.2 Handling permissions (Permissions)
* **File modifications:** allowed inside the Trusted Workspace.
* **External commands:** they require manual confirmation before running (`Ask` mode).
* **Delegation:** `/permissions` or `/config` (Allow), `--dangerously-skip-permissions` (per session), or `~/.gemini/antigravity-cli/settings.json` (global).

### 18.1.3 Starting the skills and agents (using the TUI)
After the integration script has run, you can start the skills of the individual phases in two ways in the Antigravity interface:
* **Slash commands:** every loaded skill automatically becomes a unique slash command in the prompt. The name of the command comes from the `name` field given in the frontmatter of `SKILL.md` (without the serial number). For example, to start phase 05, simply type:
  ```
  /as-analyze
  ```
* **An interactive selection menu:** by typing the `/skill` (or `/skills`) command, a visual menu pops up in the terminal, from which you can select the desired phase with the arrows (`↑/↓`) and bring it to life with the `enter` key.
* **Listing the custom agents:** with the `/agens` (or `/agent`) command you can view the registered, individually configured subagents.

## 18.2 Codex CLI (OpenAI)

If you use the **Codex CLI**, the installer works into two different places, because Codex expects the agents and the skills in a different format/location:

1. **Subagents → `.codex/agents/<name>.toml`.** Codex subagents are **TOML** files (not markdown). The installer automatically translates the markdown agent definitions into TOML, and fills in:
   * `name`, `description` (from the agent's `role`), `developer_instructions` (the full agent prompt);
   * `model` and `model_reasoning_effort` — these **take effect natively** (the value given in the file takes precedence over the spawn/`[agents]` default/parent value);
   * `sandbox_mode = "read-only"` for the read-only agents (`analyzer`, `researcher`, `doc-sync-planner`).
   * During a run the subagents can be listed with the `/agent` command, and you can switch between them.
2. **Skills → `.agents/skills/as-<name>/SKILL.md`.** Codex reads the **project-level** skills from the `.agents/skills/` folder (`.codex/skills` is only a legacy, user-level location — it is not found at project level). The skills are available as slash commands (e.g. `/as-analyze`).

> ⚠️ **Codex ↔ Antigravity mutual exclusion.** The `.agents/skills/` folder is used by **both Codex AND Antigravity**, so in practice only one of the two can be installed into a given project. The installer watches for this: it warns you in advance when the platform is selected, and if the other platform is already present (`.codex/agents/` ↔ `.agents/agents/`), it asks before the installation whether you want to continue.

---

## 18.3 GitHub Copilot (CLI and VS Code)

If you use **GitHub Copilot**, the installer writes the skills and the subagents into separate places:

1. **Skills → `.github/skills/as-<name>/SKILL.md`.** Copilot indexes the skill folder only by its description (`description`), and loads the body of a skill when you invoke it. The invocation name is the `name` field of the skill's frontmatter (e.g. `/as-write-spec`); the folder name does not matter. The invocation is `/as-…` — in the CLI and in VS Code Chat alike.
2. **Subagents → `.github/agents/<name>.agent.md`.** A skill starts a subagent by its name (e.g. `researcher`).

**Models.** Copilot does **not** honour the `model` field of a `SKILL.md`: a phase skill runs on the model of the session (`--model`, `/model`). The `model` field of an `.agent.md`, however, takes effect — the subagents run on the model given in the `copilot` block of `models.json`.

> ⚠️ **Updating an old installation.** Earlier Copilot installations of the framework wrote the skills as `.github/instructions/as-*.instructions.md` instruction files. Copilot loads these statically into every session, and together they exceed the usable context budget of the models: the CLI does not even start ("Static system messages and tool definitions exceed the model's usable context budget"). On reinstall the installer removes these files (it does not touch your own instruction files that the framework did not write), and at the end it checks with the output of `copilot instruction list` that no framework file is left loaded statically.

> ⚠️ **Copilot also reads the skill folders of other platforms** (`.claude/skills/`, `.agents/skills/`). If the same skill name also exists under `.github/skills/`, the Copilot installation wins. But if only another platform (Claude Code, Codex, Antigravity) is installed in the project, Copilot picks up that platform's skills — with a different scripts folder and without the Copilot agents. **Copilot needs the Copilot installation**; installing another platform does not replace it, and the framework does not check this.

> ⚠️ **VS Code Copilot Chat:** the skills need a VS Code that knows the `.github/skills/` folder (measured: 1.138 offers the skills, 1.108 does not, and no setting turns them on). The framework provides no fallback layout for older VS Code versions.

---
