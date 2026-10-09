> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-env/` — the framework's non-secret settings

This folder holds the framework's **machine-read, non-secret** settings, in `NAME=value` lines. It is **tracked**: it goes into the repo, and every developer and the CI see the same values.

## What goes here

- `sonar.env` — the Sonar data: `SONAR_MODE`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`, `SONAR_PROJECT_KEY`, and in `local` mode the name of the framework's container and volume (`SONAR_CONTAINER`, `SONAR_VOLUME`). `/as-project-setup` writes it.
- `alespec-issue.env` — the target of the framework issue reports: `ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>` (or `<owner>/<repo>`). `/as-project-setup` writes it; its token belongs in `.alespec-secrets/`.
- `deploy.env` — the machine-written trace of the deploy: `DEPLOY_LAST_SUCCESS=<date> <version>` (the trial deploy and every successful cycle-end deploy updates it).

`conventions.md` holds the **decisions** (why this mode, the thresholds, where the scanner settings live), and points here for the data.

## What does NOT go here

Never a credential: a token, an API key, a user / password belongs in the gitignored `.alespec-secrets/`. The scripts warn if they see a `*_TOKEN`, `*_PASSWORD` or `*_KEY` (except `SONAR_PROJECT_KEY`) row here.

## The loading order

The framework's scripts read it as text (they never `source` it). If a name appears in several places, the order is: **environment variable → `.alespec-secrets/` → `.alespec-env/`** — the former wins.
