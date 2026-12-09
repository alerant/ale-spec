# Automatic selection of models and effort levels

← [Back to the main page](../../README.md) · [Page index](README.md)

> **Principle: maximum token saving.** Every step runs on the **cheapest agent sufficient for it**; we spend the expensive model and deep reasoning only where it is indispensable. Quality does not come from the strength of the model, but from the **strict contracts** (mandatory checklists, "summary only", deterministic scripts).

The tuning happens on **two independent axes**:
- **Model** — *which* model runs (tier: `deep_reasoning_agent` / `default` / `research_agent`).
- **Effort** — *how many* reasoning/thinking tokens it burns (`high` / `medium` / `low`).

The two **do not coincide**: e.g. the fixers run on the `default` **model**, but at **`low` effort**, because they receive a precise, pre-identified defect list — they do not have to discover the problem.

**Model tier — who gets what:**

| Tier (`models.json` key) | Who gets it | Claude / Antigravity / Copilot / Cursor / Codex | Why this tier |
|---|---|---|---|
| `deep_reasoning_agent` (most expensive) | the `as-analyzer` (05) and, of the plugin subagents, `as-plugin-agent-high` — **three parallel analyses** per iteration, each with a sliced input | `claude-opus-4-8` / `pro` (tier) / `Claude Sonnet 5.5` / `claude-opus-5-5-high` / `gpt-5.6-sol` | Cross-phase consistency **diagnosis** (spec/plan/tasks/conventions) — the deepest reasoning; a mistake made here is the most expensive downstream (bad code is built on a bad diagnosis). |
| `default` | **everything else:** orchestrator skills (05, 07…), the 4 fixers (`spec`/`plan`/`tasks`/`implement`-fixer), `as-reviewer`, `as-test-reviewer`, `as-review-fixer`, `as-doc-sync-planner`, `as-test-runner`, `as-plugin-agent-medium` | `claude-sonnet-5` / `flash` (tier) / `Claude Haiku 5.5` / `claude-sonnet-5` / `gpt-5.6-luna` | The fixers receive a **finished, precise defect list** (solution/escalation, not discovery); the orchestrators do bookkeeping (marker, counter, routing) based on the **finished** report of the subagent — not diagnosis. |
| `research_agent` (cheapest) | `as-researcher` (00/01/02/03/06 + `as-brainstorm`, `as-report-bug`, `as-report-alespec-issue`), the `cycle-status` skill, `as-plugin-agent-low` | `claude-haiku-4-5-20251001` / `flash` (tier) / `Claude Haiku 5.5` / `claude-sonnet-5` (low) / `gpt-5.6-luna` (low) | Pure grep/glob/read fan-out, or deterministic script execution — **zero design judgement**; the "summary only, never raw file content" contract protects it. On Antigravity there is no tier cheaper than `flash`, so there it coincides with the `default` tier; in Cursor there is no Haiku, so there the `default` Sonnet 5 runs at `low` effort. On Codex the cheapest model available with every login is `gpt-5.6-luna` (`gpt-5.4-mini` does not run with a ChatGPT account — measured on 2026-10-11), so there the tier coincides with `default`, at `low` effort. |

**Effort allocation — how much reasoning:**

| Effort | Who gets it | Why |
|---|---|---|
| `high` (default effort) | `as-analyzer`, `as-plugin-agent-high`, and every non-overridden agent | Open-ended discovery/diagnosis, where deep reasoning pays. This is the **safe default** (the `default` effort of `models.json`). |
| `medium` | `as-reviewer`, `as-test-reviewer`, `as-doc-sync-planner`, `as-plugin-agent-medium` | Requires judgement, but along a **fixed list of criteria** (not open-ended discovery): the `as-reviewer` along the code-review list, the `as-test-reviewer` comparing the tests with the expectations of `test-conventions.md`, the spec and the plan. |
| `low` | the 4 fixers + `as-review-fixer`, `as-test-runner`, `as-researcher`, `cycle-status`, `as-plugin-agent-low` | Work that fixes a precise defect list in a targeted way, or is purely mechanical — reasoning depth does not pay here, it only burns tokens. |

**One deliberate exception:** the `as-test-runner` is mechanical (it runs only tests — unit, component, E2E; the checks of the validation, the code analysis among them, are run by the anchor runner, `plugin-run.py`, with the plugin instances of the `validate_scan` anchor, not by it), yet it runs on the `default` **model** (not the cheapest) — the multi-step Bash orchestration (port collision, config restoration) and the reliable summarisation of test output that differs per project **with consistent test names** is critical: a mistyped name could silently corrupt the failure counter of the 07 loop: counting the fix attempts and recognising an item that "comes back after two fixes" rest on the names of the items. (Its effort, however, is `low` — accuracy here is a matter of following a form, not of reasoning depth.)

**The three plugin subagents.** The instances of the factory `agent` plugin ([Plugins — `agent`](plugins.md#agent)) call one of three pre-installed subagents: `as-plugin-agent-low`, `as-plugin-agent-medium`, `as-plugin-agent-high`. The three are the same thin, read-only runner; only their model tier and effort differ (per the tables above: `research_agent` / `default` / `deep_reasoning_agent`, `low` / `medium` / `high`); the effort comes from their own row per platform in `models.json`. An instance chooses only the level in its config (`plugin_settings.subagent`: `low` · `medium` · `high`, required, with no default), never a model name — the config is shared between the platforms, the model name differs per platform; so switching an instance is one config field, and no subagent file is created per instance.

**Configuration and installation:**
- **Source:** [`prompts/models.json`](../../prompts/models.json) — per platform (`claude` / `antigravity` / `copilot` / `cursor` / `codex`) the 3 tiers as `{model, effort}` objects, plus the agents that differ from the default **as rows named after themselves** (with only the `effort` field; their model comes from the `default` tier). The `AGENT_MODEL_KEYS` dictionary of `install-helper.py` maps the `as-analyzer`/`as-researcher`/`cycle-status` stems to the tiers (`as-analyzer-exec` is deliberately not in it: the inventory of the gate hands it the candidates ready-made, so it runs on the `default` tier); whatever is in neither place, nor as its own row in `models.json`, gets the `default` model and the `default` (=`high`) effort.
- **Writing it in at install time** (`./install.sh`): Antigravity → the `model` field of the `agent.md` frontmatter (in the deprecated legacy row the `"model"` key of `agent.json`), with a **tier value** (`pro` / `flash` / `inherit`); Claude Code → the `model` + `effort` fields of the agent file's YAML frontmatter; Copilot → `model` + `reasoning-effort` (Copilot reads the effort of a custom agent from this key, not from `effort`); Cursor → the `model` field of the agent file's YAML frontmatter, **with a model identifier and a parameter in brackets**: `model: claude-opus-5[effort=high]` (Cursor knows no separate `effort:` field); Codex → the `model` + `model_reasoning_effort` keys of `.codex/agents/<name>.toml` (+ `sandbox_mode = "read-only"` for the read-only agents).
- **The skills** (orchestrator main agents, not subagents) **get neither a `model` nor an `effort`** — on any platform. A skill-level `model` is namely **not part of the base Agent Skills standard** (that only has `name`/`description`/`license`/`compatibility`/`metadata`/`allowed-tools`), but a Claude Code extension, which the target platforms **do not, or do not reliably, honour** for switching models:
  - **Codex:** SKILL.md only knows `name` + `description` → a `model` is inert.
  - **Copilot:** it does not honour the `model` field of a `SKILL.md` (measured: the skill runs on the model of the session) → inert. The `model` field of an `.agent.md`, however, takes effect: the `copilot` block of `models.json` applies to the subagents, not to the skills.
  - **Antigravity:** `model` is a field of the *agent* frontmatter, not of the skill → inert.
  - **Cursor:** it knows the `model` extension at best partially → not guaranteed.
  - **Claude Code:** the documentation promises the skill-`model` switch, but in reality it **has no effect at runtime** ([anthropics/claude-code #45191](https://github.com/anthropics/claude-code/issues/45191), closed as "not planned").
  Since a skill-`model` written in is inert in the best case and misleading in the worst (it suggests a capability that does not exist), **we inject it nowhere**. Model tuning takes reliable effect **exclusively at the level of the agents/subagents** (Claude subagent `model`/`effort`, Codex `.codex/agents/*.toml` `model`/`model_reasoning_effort`) — that is where it stays.
- **Native support for effort:** in Claude Code the subagent `effort:` frontmatter field, and in Codex the `model_reasoning_effort` field of `.codex/agents/*.toml`, **take effect natively** (the value in the file takes precedence). Copilot reads the `reasoning-effort:` frontmatter key — the installer writes that one. Antigravity's schema has no `effort` field, there the value is a **visible recommendation** (a "Recommended Effort" alert). Cursor's `model` field, on the other hand, is native — there the effort also takes effect natively in the `[effort=...]` parameter. Important: Cursor expects the **model identifier** (`claude-opus-5`), not a display name ("Opus 4.8"); on an invalid identifier it silently falls back to the parent agent's model. In Cursor the read-only agents (`as-analyzer`, `as-analyzer-exec`, `as-researcher`, `as-doc-sync-planner`) get `readonly: true`, and in Codex `sandbox_mode = "read-only"`.
- **Manual switching:** if you do not rely on the installed agents, follow the allocation above in the model and effort selector of your CLI/IDE.

**GitHub Copilot — the cost, the model of the session and the effort per phase.** Copilot counts in credits, and the main session is the decisive part of the cost (the subagents are negligible) — its length and its model decide. So under Copilot:

- **The subagents:** the `default` tier is `Claude Haiku 5.5` (medium), the `as-analyzer` `Claude Sonnet 5.5` (high), the `as-researcher` `Claude Haiku 5.5` (low); the per-agent efforts stay. `model:` and `reasoning-effort:` go into the `.agent.md`.
- **The main session:** the skills cannot ask for a model, so the installer writes the base of the session into the `.github/copilot/settings.json` of the repository — `model: claude-haiku-5.5`, `effortLevel: medium` —, it does not touch the other keys of the file. If another value already stands there, the installer warns and asks whether you keep it (details: [Installation](installation.md)). Copilot reads it only in a trusted repository: on an interactive start the CLI asks (it applies after "Yes"), in a `copilot -p` run with the `--trust-folder` switch — without it the session runs on the CLI's own default model.
- **The effort per phase:** the spec and plan writing (`/as-write-spec`, `/as-write-code-plan`, `/as-write-test-plan`) is `high`, everything else `medium`. A skill cannot ask for it, and `/clear` does not change it either — so if the level of the next phase differs, the closing message gives the restart line instead of `/clear`: `copilot --model claude-haiku-5.5 --reasoning-effort high`, then the command.
- **Credit limit:** the session can be limited with the `/limits set max-ai-credits <n>` command, or at start with the `--max-ai-credits <n>` switch.

**Antigravity specifics — the `model` field is a TIER, not a model name** ([Antigravity: Subagents](https://antigravity.google/docs/subagents))

In Antigravity's custom agent schema the `model` field takes a **model tier**, not the name of a concrete model:

```
model: pro       # the strongest tier
model: flash     # the fast/cheap tier
model: inherit   # the parent agent's model (default)
```

- **The model name is invalid.** The `"model": "Claude Opus 4.6"` written in earlier is not a tier → the subagent falls back to the `inherit` default, i.e. it **runs on the parent agent's model** (typically Flash). This is silent: the "correct" model name sits there in the file, yet the run is the parent's — this is exactly why the `as-analyzer` ran on Flash even when its definition said Opus.
- **There is no `effort` field in the schema.** The tier itself carries the capability level; that is why we write the `effort` value out only as a **visible recommendation** (alert), not into the frontmatter. This has one consequence for the allocation: since there is no tier cheaper than `flash`, `research_agent` and `default` **get the same thing** — the effort-based distinction cannot be enforced mechanically here.
- **Tier mapping:** `deep_reasoning_agent` → `pro`, `default` and `research_agent` → `flash`.
- **What a tier resolves to in `-p` mode** (measured 2026-10-06, with OAuth, from the conversation database): `flash` → `gemini-3.8-flash-tiered`, **`pro` → `gemini-3.1-pro-low`** — the **low** thinking level of Pro, although `models.json` gives `effort: high` to `deep_reasoning_agent` (the schema has no `effort`, and the tier does not carry it).
- **The model of the CI main agent** comes from the `antigravity.ci_agent` entry of `models.json` — not a tier but the `agy` CLI identifier (default: `gemini-4-hydrogen-medium`); see below: *The model of the CI main agent — `<platform>.ci_agent`*.

> The installer writes the agent in the form `.agents/agents/<name>/agent.md` (YAML frontmatter + the prompt). The old `.agents/agents/<name>/agent.json` format is measurably **not** loaded by `agy` (2026-10-06, `agy` 1.3.0): the agent does not appear among the invocable ones, and the caller rewrites its prompt itself, shortened. The old format lives on only in the deprecated `antigravity-legacy` installer row, for CLIs before `agy` 1.2.11 — details: [Agent-specific integration](platform-integration.md).

**The model of the CI main agent — `<platform>.ci_agent`.** The main agent of the centralized route (the CLI started by `.ci/ci-run-skill.sh`) gets the model and the effort from the `<platform>.ci_agent` entry (`model`, `effort`) of `models.json`; the installer reads it from the section of the CI agent wired in, and bakes it into `.ci/ci-run-skill.sh` (after a change a reinstall is needed). Here the value is **not a tier** but the CLI's own identifier; `@inherit` = no `--model` (the CLI default runs), a `null` effort = no effort switch. With an invalid effort the installation stops with the name of the field. The "· model: …" line of the run log and `--selftest` print the baked-in value. The subagents run with the tier above regardless.

**The same is the model of `./alespec`.** The non-interactive model calls of `./alespec` (`./alespec plugin setup`: the `instructions.md`, the tool list, the free-text request) run with the project's default agent, and take the model from the same `ci_agent` pair: the installer writes the `ci_agent` key into every platform's registry (`<platform-folder>/alespec-install.json`). Codex has no CI branch; `codex.ci_agent` serves only this (`codex exec -m <m> -c model_reasoning_effort="<e>"`). The default agent: `./alespec agent show` — see: [Installation](installation.md).

| CI branch | section | default | the CLI switch | the authoritative list |
|---|---|---|---|---|
| `claude-code` | `claude.ci_agent` | `claude-sonnet-5-5`, `medium` | `--model`, `--effort` (`low` · `medium` · `high` · `xhigh` · `max`) | `claude --help`; the `_model_values` list of the `claude` section |
| `copilot` | `copilot.ci_agent` | `claude-haiku-5.5`, `high` | `--model`, `--reasoning-effort` (`none` · `minimal` · `low` · `medium` · `high` · `xhigh` · `max`) | the Copilot CLI identifier (the form of `session.model`), not the display name (`Claude Haiku 5.5`) |
| `cursor` | `cursor.ci_agent` | `@inherit` (no switch) | `--model '<m>[effort=<e>]'` when set; next to `auto` no effort may stand | `cursor-agent --list-models` |
| `codex` (only `./alespec`) | `codex.ci_agent` | `gpt-5.6-luna`, `medium` | `-m`, `-c model_reasoning_effort="<e>"` (`none` · `minimal` · `low` · `medium` · `high` · `xhigh`) | `codex exec --help` |
| `antigravity` | `antigravity.ci_agent` | `gemini-4-hydrogen-medium` | `--model` (the thinking level is part of the identifier: `-high` · `-medium` · `-low`; the effort is `null`) | `agy models` |

**Why the fastest model in CI:** the validation of the PR round consists of many short model rounds, and the run time is the number of rounds × the response time — with a Pro model single responses took minutes (one measured PR round 50 minutes, ~34 minutes of it 9 slow responses). So the default is the fastest measured model: on 2026-12-07 (`agy` 1.5.22) a 300-word answer at the medium levels took 23 s with Hydrogen, 42 s with Neon and 48 s with Carbon (the former `gemini-3.8-flash-medium` is no longer in the `agy models` list). A stronger model (e.g. `gemini-4-neon-high`) can be chosen when the quality is needed; with a key (`GEMINI_API_KEY`) only Gemini models are available, and with a free key Pro does not run.

**Cursor specifics — the subagent `model` field** ([Cursor: Subagents](https://cursor.com/docs/subagents))

The fields of a Cursor subagent frontmatter: `name`, `description`, `model`, `readonly`, `is_background`. **There is no separate `effort:` field** — the parameters attach to the model's identifier in square brackets, separated by commas:

```yaml
model: claude-opus-5[effort=high]        # effort= / context= / fast=
model: claude-sonnet-5[effort=low]
model: inherit                            # the parent agent's model (default)
```

Three things that easily mislead:

1. **It expects an identifier, not a display name.** The form `model: Opus 4.8` is not valid; it has to be `claude-opus-5` / `claude-sonnet-5`.
2. **The labels of the model picker UI are not the frontmatter form.** The slugs visible in Cursor's interface in the style of `claude-opus-5-thinking-high` / `gpt-5.6-sol-medium` are the names of the *picker*; the documented frontmatter form is the identifier + `[effort=…]`. From Claude, only `-thinking-high` exists in the slug list, so the forms `-thinking-low` / `-thinking-medium` are invalid — and they would fail precisely for the low-effort agents (fixers, `as-test-runner`, `as-researcher`).
3. **An invalid value is SILENT.** If Cursor does not recognise the identifier — or recognises it but there is no entitlement for it (an admin disabled it, the plan does not include it, or with a legacy request-based plan Max Mode would be needed) — then it **falls back to the parent agent's model without an error message**. The symptom only shows in the behaviour: e.g. the `as-analyzer` seemingly runs, but not on Opus 5.

For this reason, always write a **model identifier into the `cursor` section** of `models.json`; the effort is appended by the installer (`install-helper.py` → `inject_cursor_agent`). One tier divergence belongs here too: **there is no Haiku in Cursor**, so `research_agent` gets the `default` Sonnet 5 at `low` effort — the same solution as with Flash on Antigravity.

**Today's Cursor setting: `auto` everywhere, with one exception.** On Cursor Team the third-party models (`claude-*`, `gpt-*`) run from a separate, smaller API budget than Cursor's own models (the Auto budget) — if every subagent gets a named model, the whole subagent load falls on the API budget, and one validation cycle can exhaust it. That is why the tiers stand on `auto` in the `cursor` block of `models.json`. **The exception is the tier of the `as-analyzer`** (`deep_reasoning_agent`): a pinned strong model, with a **measured** identifier — `claude-opus-5-5-high` ("Claude Opus 5.5 1M High", from the list of `cursor-agent --list-models`). Only the `as-analyzer` belongs to the tier, and only `05` calls it (three scopes per iteration, at most three iterations): at most nine calls per cycle, a small part of the whole load. The effort is part of the identifier here (`…-high`), so `effort` is `null` in `models.json`. **The installer checks the identifier:** if `cursor-agent` is available, after the installation it compares it with the list of `--list-models`, and warns loudly if it is not in it (otherwise Cursor would silently pick something else); if the CLI is missing or not logged in, it says in one line that the check was skipped. If the API budget runs out, Cursor does not start the subagent — that is the branch of the unknown subagent: the skill stops, it does not fill in silently.
