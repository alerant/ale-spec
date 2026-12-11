> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-secrets/` — the project's secrets

This folder holds the secrets needed for **local** runs (for example the Sonar token, or a notification webhook address). Its contents **never go into the repo**: `.gitignore` excludes them with the `.alespec-secrets/*` rule, except for `README.md`. The trial deploy hook (`.alespec-hooks/sandbox.sh`) gets the secrets of the deployment from here: the framework loads them into the environment of the hook.

## The shape of the files

- Any file name in the folder (recommended: `local.env`), one `NAME=value` pair per line.
- Lines starting with `#` are comments. Quotes around the value are optional.
- The framework's scripts read the file **as text** and never `source` it: command substitution (`$(…)`) is not executed.

## Who loads it?

The framework's scripts (`run-tests.py`, `plugin-run.py` — the plugin instances read their secrets by name —, `ci-run-review-merge.sh` …) load it on startup. Two rules:

1. If the variable is already set in the environment (for example in CI, from the secret store), **the environment wins** — the file does not overwrite it. The order: environment variable → `.alespec-secrets/` → `.alespec-env/` (the framework's tracked, non-secret settings).
2. Only the variable **name** appears in the output, never its value.

A missing file is not an error: in CI the secret store injects the secrets, with no file.

## What you must not do

- Commit or share it (chat, ticket, screenshot).
- Show or type its contents to the agent. The prompts and `conventions.md` refer only to the variable **names**.
- Put real values in this README: only names belong here.
- Put a secret into `.alespec-env/`: that folder is tracked and goes into the repo — the scripts warn if they see a `*_TOKEN`, `*_PASSWORD` or `*_KEY` row there.

If a secret did get into a commit, replace it: git history keeps it.

## The agent's read ban

On Claude Code the installer forbids reading and writing `.alespec-secrets/**` with a `permissions.deny` rule in `.claude/settings.json`. On other platforms (Cursor, Copilot, Codex, Antigravity) you must do this by hand in the platform's own settings: make the `.alespec-secrets/` path unreadable for the agent (for example add it to the platform's ignore list).

## The project's variables

_The **names** of the variables in use, with a one-sentence description (no values):_

| Name | What it is for |
|------|----------------|
| `<IDENTIFIER>_<NAME>` | the secret of a plugin instance — the instance's config (`.alespec-plugins/instance/<NN>-<name>/config.json`) holds only its name, for example `SONAR_REMOTE_TOKEN` (a `sonar-remote` instance), `JIRA_COMMENT_TOKEN`, `TEAM_SLACK_WEBHOOK_URL`; `/as-project-setup` asks the identifier (with a recommendation) when the instance is set up. In the central CI the secret goes among the secrets of the CI platform |
| `ALESPEC_ISSUE_GITHUB_TOKEN` | sending the framework issue reports (`alespec-issue.env`; with the `alespec-repo` target): a GitHub token, only for the target repo, with `Issues: Read and write`. If it is set, the report goes through the GitHub API, without `gh` |
