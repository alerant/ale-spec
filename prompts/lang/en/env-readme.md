> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-env/` — the framework's non-secret settings

This folder holds the framework's **machine-read, non-secret** settings, in `NAME=value` lines. It is **tracked**: it goes into the repo, and every developer and the CI see the same values.

## What goes here

- `local/` — the machine state of the plugin instances (for example the port, the container and the volume name of `sonar-local`, `<instance>.json`); the folder hides itself from git with its own `.gitignore` — the plugin writes it, nothing to do by hand.
- `alespec-issue.env` — the target of the framework issue reports: `ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>` (or `<owner>/<repo>`). `/as-project-setup` writes it; its token belongs in `.alespec-secrets/`.
- `agent.local.env` — the default agent of `./alespec`: `ALESPEC_DEFAULT_AGENT=<platform>`. **It differs per developer, so it is not tracked** (it is in `.gitignore`); written by the installer (`--default-agent`) or by `./alespec agent set <platform>`.
- `deploy.env` — the machine-written trace of the deploy: `DEPLOY_LAST_SUCCESS=<date> <version>` (the trial deploy and every successful cycle-end deploy updates it).
- `secret-exceptions.txt` — the exception list of deliberately tracked development / test keys: one `<path> # <origin>: <reason>` per line (for example `config/dev-tls.key # locally generated: key of the local test certificate, not used in production`). The secret protection only warns about a tracked private key on the list, it does not stop the commit; the list has no effect on a file under `.alespec-secrets/` or on a secret literal in the bug material. The framework writes it when a commit stops on a tracked key, asks about its origin key by key, and you say it is a deliberate test key (in a separate `chore: secret-exceptions — <file>` commit), or `/as-project-setup secret-exceptions` does; you can extend it by hand, too. **Not a platform approval:** the list lets only the framework's secret protection through — your agent platform's permission system or the server's push protection may still stop a commit with a key, and a real key stays in the git history. **Not a secret**: it holds only paths and reasons; the settings loader does not read it as `NAME=value` lines.

`conventions.md` holds the **decisions** (why this mode, the thresholds, where the scanner settings live), and points here for the data.

## What does NOT go here

Never a credential: a token, an API key, a user / password belongs in the gitignored `.alespec-secrets/`. The scripts warn if they see a `*_TOKEN`, `*_PASSWORD` or `*_KEY` (except `SONAR_PROJECT_KEY`) row here.

## The loading order

The framework's scripts read it as text (they never `source` it). If a name appears in several places, the order is: **environment variable → `.alespec-secrets/` → `.alespec-env/`** — the former wins.
