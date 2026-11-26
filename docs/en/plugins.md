# Plugins

← [Back to the main page](../../README.md) · [Page index](README.md)

One point of the framework can be filled by a **plugin**: a folder that describes itself (`plugin.json`) and gives small programs (hooks) that run at defined moments of the framework. This is how, for example, the code analyzer of the validation can be swapped: the framework itself brings Sonar as a built-in plugin, but the project can bind its own tool too, through the same contract. This page describes the plugin model — the kinds, the places, the `plugin.json`, the hooks and the `result.json`, the binding in `conventions.md` — and at the end gives a complete, small example of a plugin of your own.

## What a plugin is

A plugin is a folder: `plugins/<kind>/<name>/`, holding the `plugin.json`, the hooks (by convention under `hooks/`) and — if the plugin speaks to the user or to an agent — its language texts (`lang/<language>/`). The name is lowercase letters, digits and hyphens (`[a-z0-9-]`), and it matches the folder name.

The schema knows four kinds; **in this framework version only `command` works**:

| kind | what it is for | today |
|---|---|---|
| `command` | an external tool at one point, with a lifecycle: pre-check, preparation, running the command, the verdict, the teardown — for example a code analyzer in the static step of the validation | **works** |
| `agent` | an agent | not supported yet |
| `skill` | a skill | not supported yet |
| `tool` | a tool | not supported yet |

A folder of another kind is not an error as long as nothing refers to it; if you bind such a plugin, loading stops with `exit 2` ("not supported in this framework version yet: …").

## Where plugins live

There are two places, and **the name is unique across the two**:

| place | what is there | who keeps it |
|---|---|---|
| the framework's built-in plugins | the installer puts them next to the scripts: `<platform-scripts-folder>/plugins/<kind>/<name>/` (for example `.claude/scripts/plugins/command/sonar/`) | the framework — framework files, a reinstall updates them ([Installation](installation.md)) |
| the project's own plugins | `.alespec-plugins/<kind>/<name>/` in the root of the repo | the project — **tracked**, you copy them in by hand (there is no `plugin add` command) |

If the same name stands in both places (or in two kind folders), the framework does not choose between them and does not let one override the other: loading stops with `exit 2` and prints both paths — rename the project's plugin (the folder and the `name` field of the `plugin.json`).

`.alespec-plugins/` is **the project's code**: the code review sees it, it counts into the fingerprint of the cycle's code, but the fixing round of the validation may not write it (a fixer may not change the hook that gives the verdict). The installer does not create the folder, but if it exists, it writes a generated `README.md` into it; uninstalling leaves it in place.

The loader shows the visible plugins:

```bash
python3 .claude/scripts/plugin_loader.py list          # name, kind, place; code analyzers marked `analyzer`, the error in the row of a broken plugin
python3 .claude/scripts/plugin_loader.py show <name>   # the checked description of one plugin (exit 2 on error)
python3 .claude/scripts/plugin_loader.py text <name> setup_interview   # the path of a language text of the plugin, in the project language
```

## The `plugin.json`

| field | required | meaning |
|---|---|---|
| `name` | yes | the name of the plugin — the folder name |
| `kind` | yes | the kind — the name of the parent folder (`command`) |
| `version` | yes | the version of the plugin (free text, for example `0.1.0`) |
| `description` | yes | one sentence per language: `{"hu": "…", "en": "…"}`, with at least one language |
| `phases` | no | which phase its row may stand in: `implement`, `validate` (default: `["validate"]`) |
| `analyzer` | no | `true`: the plugin is a code analyzer — the `Code analyzer` field may name only the row of such a plugin |
| `hooks` | no | hook → the path of the file relative to the plugin folder (`check`, `setup`, `command`, `verdict`, `teardown`, `forget-cycle`); the value of `verdict` may also be `builtin:exit-code` or `builtin:sarif`; a missing `verdict` = `builtin:exit-code` |
| `sarif` | for `builtin:sarif` | `{"file": "{round}/<file>.sarif", "threshold": "high"}` — the SARIF file (placeholders: `{round}`, `{out}`, `{cycle}`) and the threshold (`info` · `low` · `medium` · `high` · `critical`) |
| `items` | no | the defaults of the items: `fixer` (`as-implement-fixer` — the default —, `as-review-fixer` or `none`) and `blocking` (default: `true`) |
| `settings` | no | the plugin's own settings (the framework does not interpret them; Sonar's, for example, are the name of its settings file and of its CI variables) |
| `texts` | no | the paths of the language texts, with a `{lang}` placeholder: `setup_interview` (the setup interview), `conventions_section` (the section template of `conventions.md`), `fix_guide` (the guide of the fixer agent) |

The loader checks every field (the required fields, the name and the kind matching the folders, the existence of the hook files, the phases, the name of the fixer), and stops with `exit 2` at the first error, with its place.

## The hooks

The old plugin model with hooks is gone: a plugin is a black box with one entry point. Its input is `input.json` (written by the framework; a `command` plugin gets its path in the `AS_INPUT` environment variable), its answer is `<out_dir>/result.json` (`contract`, `status` — `PASS` · `SKIPPED` · `FAIL_FIXABLE` · `FAIL_FATAL` —, `message`, `items[{id, text}]`, `reports`, `instructions`). The schemas sit next to the scripts: `plugin-input.schema.json`, `plugin-result.schema.json`; from the framework a plugin may import only the `alespec_plugin.py` helper module.

## The `result.json`

The verdict of every static row is a `result.json` in the round folder: `<round folder>/plugins/<row>/result.json` (with the name of the **row**). The plugin's `verdict` hook writes it (into `AS_OUT_DIR`); the built-in verdicts — the exit code and `sarif:` — write the same.

| field | meaning |
|---|---|
| `plugin` | the name of the plugin |
| `verdict` | `PASS` · `FAIL` · `ENV` · `STOP` · `SKIPPED` |
| `reason` | one sentence — required for a non-`PASS` verdict |
| `items[]` | the items; per item: `id` (a **stable** identifier — the stopping counter matches on it, the same defect gets the same one in two rounds), `title`, `blocking` and `fixer` (when missing, the `items` default of the `plugin.json`), optionally `severity` (`info` … `critical`), `location` (`file:line`), `evidence` (an evidence file, **inside the round folder**) and `threshold` (`true`: the item is a threshold, not a concrete finding) |
| `artifacts[]` | further outputs of the plugin (for example its report) |

**The blocking items are the failed elements of the round:** they go into the work list of the validation, each with the fixer of its `fixer` field (`as-implement-fixer` or `as-review-fixer`; an item with the `none` fixer cannot be fixed — the loop stops). The fixer gets the item's `evidence` and — if the plugin gives one — the plugin's fix guide (`fix_guide`). A non-blocking item goes into the report only.

**An invalid `result.json`:** a missing file, broken JSON, an unknown verdict, a non-`PASS` verdict without a reason, an item without `id` or `title`, evidence outside the round folder and a `FAIL` without a blocking item (the fixing loop would get no work) set the row to `STOP` (`exit 2`), naming the reason.

## Binding in `conventions.md`

A plugin runs if a row of the `## Static and security checks` table of `conventions.md` binds it: the value of the `Failure` cell is `plugin: <name>`.

```markdown
## Static and security checks

| Check | Command | Failure | Phase |
|---|---|---|---|
| sonar | `sonar-scanner -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` | `plugin: sonar` | validate |
| lint | `npm run lint` | exit code ≠ 0 | implement, validate |
```

The `Phase` of the row may only be a phase listed in the plugin's `phases` (another value is `exit 2`). The `Command` cell goes to the plugin's `command` hook; without such a hook, the framework runs it verbatim.

**The code analyzer.** The single field of the mandatory `## Code analysis` section of `conventions.md` says which row is the project's code analyzer:

```markdown
## Code analysis

- **Code analyzer:** `sonar`
```

The value is the name of one (or, with commas, several) rows of the static table — the verdict of the row is `plugin: <name>` with an `"analyzer": true` plugin, or `sarif: …`, and its `Phase` is `validate` —, or explicitly `none — <who, when, why>`; it cannot be `undecided`. `conventions-check.py values` measures it, and the DoD of the validation measures against it too: "every test, the code analyzer (if not `none`) and the code review passed". The details: [Quality gates — Code analysis](quality-gates.md#code-analysis).

**The pre-check.** You can call the `check` hook of the bound plugins without running them — the closing gate of `/as-project-setup` and the pre-check of the central CI do the same:

```bash
python3 .claude/scripts/plugin-run.py --preflight
```

The central CI calls the same with `--ci` (the plugin then looks at the CI's settings — Sonar, for example, at the `Sonar mode in CI` field and the CI variables); the exit code is that of the hooks (`0` · `2` · `4`), and `10` is a "not run" line here, not an error.

When asking about the code analyzer, `/as-project-setup` offers from `plugin_loader.py list`; if you choose a plugin, it walks through the plugin's setup interview (`setup_interview`), and if the plugin gives a section template (`conventions_section`), it writes the section into `conventions.md` from it too.

## The built-in Sonar plugin

Sonar (SonarQube / SonarCloud) is a built-in `command` plugin of the framework, marked as a code analyzer (`plugins/command/sonar/`). It uses every hook: `check` looks at the setup and the reachability of the server (in `local` mode it also starts the framework's own container), `command` writes the address and the key of the run into the scanner command, `setup` runs the baseline scan in `local` mode before the first analysis of the cycle, `verdict` asks the API for the Quality Gate, `teardown` stops the container, and `forget-cycle` deletes the cycle's key. Its settings live in the `## Sonar quality check` section of `conventions.md` (the two mode fields), in `.alespec-env/sonar.env` and in `.alespec-secrets/` — the plugin's setup interview fills in this section, and it stands only if Sonar is bound. Its report: `<round folder>/plugins/sonar/sonar-report.md`. Its manual command line (`mode`, `check`, `effective-mode`, `reachable`, `ensure-local`, `stop-local`, `init-local`, `delete-key`) is in the plugin's `hooks/sonar_common.py`. Its setup — the modes, where the address, the key and the token live, the per-language scanner setup, coverage: [Setting up the Sonar plugin](sonar-plugin.md); the details of the verdict: [Quality gates — Sonar as a built-in plugin](quality-gates.md#sonar-as-a-built-in-plugin).

## See also

- [Quality gates, decision log and review](quality-gates.md) — the code analysis in the validation and the details of the Sonar plugin;
- [conventions.md — Project conventions](conventions.md) — the static table and the `## Code analysis` section;
- [The self-healing loops](self-healing-loops.md) — how a blocking item becomes fixing work;
- [Installation](installation.md) — the installed `plugins/` tree and the `.alespec-plugins/` folder;
- [Troubleshooting](troubleshooting.md) — when loading a plugin or its verdict stops.
