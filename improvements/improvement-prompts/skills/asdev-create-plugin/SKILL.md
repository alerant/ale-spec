---
name: asdev-create-plugin
description: Intake of a new factory plugin into the framework — a round taken up in plugin shape (updating main, number, branch, the list and the -tasks.md with the plugin's questions and the usual packages). Status → In specification.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[the plugin's name and purpose]"
---

# asdev-create-plugin — a new factory plugin: intake of a round

Every plugin of the framework is a **factory** plugin: its code lives in the ale-spec
repository's `prompts/plugins/<name>/` folder, the project installs it with `install-plugin`,
and `./alespec plugin setup <name>` instantiates it. A new plugin is therefore **an improvement round** —
this skill is the round's intake, in plugin shape. Output: the list and the `-tasks.md`, the
branch, the intake commit. You do **not** write the plugin's files: the round's execution
(`/asdev-impl-improvement-from-spec`) makes them, from the pattern in `templates/`.

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading and the round's frame

The same as `/asdev-create-improvement-spec` (steps 1–4 of
`../asdev-create-improvement-spec/SKILL.md`): the common rules, the meta-prompt,
`framework-development.md`; updating `main`; the number (`improvement-gate.py next-number`);
the branch; the list and the `-tasks.md` by the common template, in the User's language. Read
the plugin contract too: `docs/hu/plugins.md` (or `docs/en/plugins.md`),
`prompts/scripts/alespec_plugin.py`, the two schemas (`prompts/scripts/plugin-*.schema.json`)
and a similar factory plugin (`prompts/plugins/<name>/`). **You know the points** from the
catalog and the point reference — you do not copy their list, you always read it from there:
`python3 prompts/scripts/plugin_loader.py catalog` (the points in run order), and the point
map of `docs/hu/plugins.md` (`#anchor-map`), the point reference (when it runs, the folder,
CI) and the point consequences (what a `FAIL_*` means there).

## 2. The type — before you ask anything

A new factory plugin can **only be of type `command`** (its own `run.py`). If the User's need
is calling a tool of an MCP server or a check by a subagent, that is **not a new plugin**: it
is a new **instance** of the factory `mcp` or `agent` in the project
(`./alespec plugin setup mcp` / `./alespec plugin setup agent`, with its own `instructions.md`). Then say so, recommend the
instance **together with the suggested point** (from the catalog, by its role — for example a
Confluence source on a source point `cycle_open_sources` / `spec_sources` /
`plan_code_sources` / `plan_test_sources` / `implement_sources`, a code analysis on
`validate_scan`, a notification on a 09 `after_` point; reading a company knowledge base or the
cycle's given pages, or a review against company standards, is the factory `knowledge-base`
plugin, which binds itself to those points), and stop without a round. If the
User's need is a simple command line (lint, a script), that is an instance of the factory
`command` — also not a new plugin.

## 3. The plugin's questions — into section 4 of the list

In the common question form (with context, with a recommendation, one at a time) — the
answers go among the decisions:

1. **the name** (lowercase letters, digits, hyphens; unique under `prompts/plugins/`) and a
   one-sentence English description;
2. **what it examines, what it does** — the inside of the black box (tool, container, API);
3. **the default binding:** the point and the `priority`; whether a `teardown` is needed (and
   on which point). You show the User **the selectable points per phase** (from the catalog
   and the point reference: the name, when it runs, what a `FAIL_*` leads to there; for the
   source points, that the plugin's output becomes a source of the spec / plan), and
   recommend one, with a one-sentence reason;
4. **the rule of the four statuses:** when `PASS`, `SKIPPED`, `FAIL_FIXABLE`, `FAIL_FATAL` —
   and what the point's consequence is (`docs/hu/plugins.md`, the point consequences); the
   optional `warnings` field for what should show as a `⚠` line without failing;
5. **the stable `id`:** the same failure gets the same one in every round (the fixing loop's
   repeat counter builds on it) — what it consists of (rule, file, line-independent
   fingerprint);
6. **the `check`:** what it looks at at the end of setup and in the self-test (tool,
   reachability, secret) — a missing machine is `FAIL_FATAL` with `instructions`, not a
   failed installation;
7. **the `plugin_settings`** and their defaults (`defaults.plugin_settings`), the questions
   of the setup schema (`setup.json`: per setting a typed question — `string`, `url`, `enum`, `bool`, `int`,
   `list`, `secret-name`, `points` —, its default, its condition `when`, and a `fanout` when one answer makes
   several instances), the **names** of the secrets (`<IDENTIFIER>_<NAME>`: the setup engine always asks the
   identifier, a `secret-name` question gives only the ending). The engine is generic — nothing of the
   plugin is hard-wired into it; what a question needs beyond the type goes into the schema:
   - a **URL list** (several pages, several addresses): `"type": "list", "item": "url"` — the engine asks
     it on numbered lines (`1>`, `2>`; an empty line ends) and tries every address;
   - **reachability:** every `url` (and URL-list item) is tried without credentials (`401`/`403`/`404` is
     only a warning, an unreachable address asks "keep anyway"); `"probe": false` switches it off;
   - **cleaning a pasted address** — the declarative `normalize` (no code): `rewrite`
     (`[[regex, replacement], …]`), `require` (a regex the address must match — its error text is the
     `invalid_url` key of both lang files, with `{value}`), `keep` (`origin` / `url` / `hostname`),
     `path_until` (the path is kept up to the first of these segments), `path_unless_host` (a host regex
     where the path is dropped), `extract` (`{"<question id>": "<regex with one group>" | "@scheme" |
     "@port" | "@path_until"}` — fills other questions' defaults from the same address);
   - **a proposed default from the project** — `detect`: a built-in fact (`"project_name"`,
     `"dev_url"`) or a list of rules `[{"file": "<path>" | ["<path>", …], "pattern": "<regex with one
     group>"}` or `"value": "<fixed value>"}]` — the first hit wins;
   - the defaults' order on a new instance: an earlier instance of the same plugin (same role first),
     then `default`, then `detect`;
   - **a project reference line** (an address the whole project names in `conventions.md`, not a setting of
     the instance): a `conventions:<kind>` question — the kinds are fixed: `lld` · `hld` · `knowledge_base` ·
     `publish` (`plugin_conventions.KINDS`); its answer goes into the instance's `to-conventions.json`, and the
     framework writes the line (`plugin_conventions.sync`: the project setup's `render`, `plugin setup |
     update | unset`, `plugin conventions`). The plugin **never writes `conventions.md`** and reads the line
     with `ctx.references("<kind>")` (without the line it gets the instance's own value). A new kind is a
     framework change (the kind, its label in both languages, the reference question of the setup engine),
     not part of the plugin — the list names it as a separate decision;
   - a **`fanout`** makes several instances on different points: the engine warns at the start and
     keeps them together as a **group** (`.alespec-plugins/groups.json`) — `update`, `delete`, `check`,
     `enable`, `disable` take the whole group with `--group`; you do not write anything for this;
8. **the conditions of running:** container, network, CI (`skip_in_ci` / `only_in_ci`),
   time limit (`timeout`).

## 4. The usual packages — into section 5 of the list

- **the plugin's files:** `prompts/plugins/<name>/plugin.json` (with a `summary`: a few ASCII English
  words, at most 48 characters — the menu shows it beside `name (type)`), `run.py`, `setup.json` (the
  setup schema) — in English —, and the setup texts in both project languages: `lang/hu/setup.json`,
  `lang/en/setup.json` (the plugin's only language folder; the texts are matched to the questions **by
  `id`**: every question has a `label` and a `help`, every `enum` choice a label; a `normalize` with
  `require` needs the `invalid_url` key); from the framework only `alespec_plugin` can be imported; the
  pattern is `templates/`; `plugin_loader.py validate` measures the schema, the rules and the two texts;
  a new plugin shows up in the menu and in `./alespec plugin setup` by itself, nothing to register;
- **the T0 cases:** a `tests/lib/t0plugins_<name>.py` module (the pattern:
  `templates/t0_cases.py`), wired into the `CASES` of `tests/lib/t0scripts.py`; a fake server
  / fake CLI stands in for the real tool; `plugin_loader.py validate` and `selftest` too;
- **the documentation:** a subsection in the factory-plugin section of `docs/{hu,en}/plugins.md`
  (what it is for, on which point, the `plugin_settings`, the secrets, an instance config, the
  typical failures);
- **9. Documentation** with the usual grep measurement — a row for every decision (`improvement-gate.py
  doc-check <list>` green) —, **6.1 Testing** with `type: targeted`.

## 5. The intake commit and the closing message

Like steps 5–6 of `/asdev-create-improvement-spec` (`docs: improve-listNN — intake`;
Hungarian round: `docs: improve-listNN — felvétel`), without push. The next step:
`/asdev-validate-improvement improve-listNN`. Do **not** recommend `/clear` here.
