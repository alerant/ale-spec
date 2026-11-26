# <name> — setup interview

The model follows this during `/as-project-setup <instance>`, asking in the project's language
(quote or summarise this text, do not rewrite it). Write the answers under `plugin_settings` of
`.alespec-plugins/<instance>/config.json`.

1. **<setting>** — <what it is, the proposed value from the repository, when to choose what>.
2. **The secret** — propose the variable NAME `<INSTANCE>_<NN>_TOKEN` (upper case; the instance
   number is the `NN` of `<NN>-<name>`), write it into `token_env`. Never ask for the value: tell
   the developer to put `NAME=value` into a file of `.alespec-secrets/` (in CI: the secret store).
3. **CI** — should the instance run in the central CI (`skip_in_ci` / `only_in_ci`)?

At the end: `python3 <platform-scripts-folder>/plugin-run.py --check <instance>` — on `exit 2`
pass the `message` and the instructions on, and fix the setting with the developer.
