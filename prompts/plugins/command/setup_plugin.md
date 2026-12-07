# command — setup interview

You configure one instance of the general `command` plugin (`.alespec-plugins/<instance>/config.json`,
the `plugin_settings` key). The instance runs one command line in the project root: exit code 0
is `PASS`; any other code is `FAIL_FIXABLE` with one item, and the full output goes into the
report `command-output.log`. One instance = one command; for lint and type checking create two
instances (for example `03-lint` and `04-typecheck`). The quick checks of the implementation (lint,
type checking, a fast secret scanner, the configuration binding check) are instances bound to
`implement_check`; the heavier checks of the validation go to `validate_scan`. Explain each question in one or two
sentences, give a recommendation, and accept the developer's answer. Leave the framework fields
(`run`, `teardown`, `enabled`, `timeout`) to `/as-project-setup`; the default binding is
`validate_scan`, priority 20, and the framework's timeout is 1800 s unless the config sets `timeout`.

## Questions

1. **Command line** (`cmd`) — required. Run by the system shell in the project root, so pipes and
   `&&` work. Recommend the project's own script if it has one (`npm run lint`, `make typecheck`,
   `./scripts/check.sh`); look at `package.json`, `Makefile`, `pyproject.toml` and suggest. The
   command must exit non-zero on a problem and must not change files (no auto-fix flags such as
   `--fix`): the fix loop works on the reported items. Two placeholders are filled in at run time:
   `{out_dir}` — the instance's output folder (relative to the project root; for a report file of
   the tool, e.g. `ruff check . --output-file {out_dir}/ruff.txt`), and `{cycle}` — the cycle id
   (`cycle-NN`; empty in a small change).
2. **Teardown command** (`teardown_cmd`) — optional, only when the instance is also bound to a
   teardown (for example stopping something the command started). Default: empty.
3. **Where it runs** — `skip_in_ci: true` when the command needs something only the developer's
   machine has (a local service, a GUI); `only_in_ci: true` when it should run only on the CI
   runner. Default: both false (it runs everywhere). Never both true.
4. **Secrets** — the command inherits the environment; if it needs a token, tell the developer to
   put it into `.alespec-secrets/local.env` (create it if missing) under a name from the identifier question of `/as-project-setup` (always asked; the names are `<IDENTIFIER>_<NAME>`, no sequence number)
   (for example `LINT_TOKEN`) and to reference the variable inside the command. Never write a secret value
   into the config: it is committed.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means the command line is set and its program is found (on PATH, or as a path in the
project). On `FAIL_FATAL`, show the message and the instructions and offer to fix the command line;
the check does not run the command itself. Suggest one trial run of the command if the developer
wants to see its output before the next validation.
