> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-plugins/` — the project's plugins: code and instances

This folder belongs to the **project**, and it is **tracked**: it holds the project's plugin **code** (`src/`) and **instances** (`instance/`), shared by every installed agent. One folder of `instance/` is one instance: `.alespec-plugins/instance/<NN>-<name>/config.json` (for example `01-sonar-local/config.json`); an `mcp` or `agent` instance also has its `instructions.md` next to it. Reading the company knowledge base (on the source anchors) and the review against the standards (`validate_scan`) is the `knowledge-base` instance's work: its task is in its code, so an `instructions.md` is needed only for the project's own focus. A `jira` instance may take the cycle's issues from `cycle-sources.md` (`issues_from: cycle-sources`) and move them along the cycle's anchors with `transition_map`; issues left out show as `⚠` lines. The `knowledge-base` instance, the `jira` reader and the `confluence-docbridge` `design-input` instance also answer the questions of `/as-brainstorm` (the `brainstorm_sources` anchor; their setup binds them there): their answers go into the git-ignored `.as-brainstorm/plugins/`. The `confluence-docbridge` code stands as one instance per role, with one shared Confluence account and token: the `design-input` instance reads the Confluence page of the LLD (and HLD) line of `conventions.md` live in every planning phase (at the cycle's source anchors and at `before_doc_sync`; its text never enters the repository); the `doc-sync` instance publishes the `docs-generated/` documents into its own folders under the project's Confluence folder named in `conventions.md` after the green gate of `/as-doc-sync` (`after_doc_sync`); a failure is a `⚠` line, and `--only <instance>` publishes again.

## Code and instance

- **The code** of a plugin is in `src/<code>/` — a framework file, shared by every agent; do not edit it. It is installed from the framework's factory plugins with `install-plugin.sh <code>` (Windows: `install-plugin.ps1 <code>`), run from the ale-spec repository; `install-plugin.sh --list` shows them, and `--uninstall <code>` removes a code (the instances built on it stay). The framework installer always installs the base plugins `agent`, `command`, `mcp` and `sonar-local` (they cannot be uninstalled). The project has no plugin code of its own.
- **An instance** is created (`setup <code>`), configured (`update <instance>`), switched on and off (`enable` / `disable`), and taken off (`unset`) by the `./alespec plugin` commands — do not write it by hand. One code can have several instances (two MCP servers, two `command` checks). The instances one setup created together (e.g. the jira reading, moving and Done instances) are a **group** in `instance/groups.json`: `update <instance> --group` changes their shared settings together, `unset <instance> --group` takes them off together; the commands keep the file — do not edit it by hand.

## The `config.json`

```json
{
  "plugin": "<code>",
  "enabled": true,
  "run": [{"point": "validate_scan", "priority": 10}],
  "teardown": [],
  "timeout": 1800,
  "plugin_settings": {}
}
```

`plugin` names the installed code; `run` and `teardown` bind the instance to the points of the phases; the optional `on_fatal` (`stop` | `ask`, only on `validate_scan`) says whether the instance's `FAIL_FATAL` stops validation or the phase asks; `plugin_settings` belongs to the plugin. A secret is never written here — only the name of its variable, the value lives in `.alespec-secrets/`. The full description (the points, the answer of a plugin, the factory plugins): the "Plugins" page of the framework's documentation (`.alespec-docs/plugins.md`), or ask `/as-help`.

## Part of the code

The instances (`instance/`) are the project's code: the code review sees them, they count into the fingerprint of the cycle's code, and the fixing round of the validation may not rewrite them. The code (`src/`) is a framework file: it stays out of both.
