> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-plugins/` — the project's own plugins

This folder belongs to the **project**, and it is **tracked**: the project's own plugins go here, copied in by hand (there is no `plugin add` command in this framework version). One plugin is one folder: `.alespec-plugins/<kind>/<name>/`. Today the `command` kind works — an external tool (for example a code analyzer) at one point, in the static step of the validation.

## How it is bound

A row in the `## Static and security checks` table of `conventions.md` whose `Failure` cell is `plugin: <name>`; if the plugin is the code analyzer, the `Code analyzer` field of the `## Code analysis` section names this row. The row is run by `static-checks.py`: the hooks of the plugin (`check` → `command` → `setup` → the command → `verdict`) write the verdict of the row into the round folder (`plugins/<row>/result.json`).

## The minimum of `plugin.json`

```json
{
  "name": "<name>",
  "kind": "command",
  "version": "0.1.0",
  "description": {"hu": "<egy mondat>", "en": "<one sentence>"},
  "analyzer": true,
  "hooks": {"verdict": "hooks/verdict.py"}
}
```

`name` is the folder name, `kind` is the parent folder. The name is unique among the framework's built-in plugins too (on a clash the run stops). The full description (the hooks, the exit codes, the fields of `result.json`, an example): the "Plugins" page of the framework's documentation (`.alespec-docs/plugins.md`), or ask `/as-help`.

## Part of the code

The folder is the project's code: the code review sees it, it counts into the fingerprint of the cycle's code, and the fixing round of the validation may not rewrite it (a fixer may not change the hook that gives the verdict).
