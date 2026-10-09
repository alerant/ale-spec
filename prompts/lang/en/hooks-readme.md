> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-hooks/` — the project's hooks

This folder belongs to the **project**: from here the framework calls the project's own steps that the framework does not know. It is **tracked**: it goes into the repo, the developer machine and the CI run the same file. The installer only creates a missing skeleton, it **never overwrites or deletes** an existing file — except this `README.md`, which belongs to the framework.

## `sandbox.sh` — the trial deploy

If a cycle affects the deployment, the full round of the validation (locally, in the PR round and in the fix loop of the PR-less end of the cycle) calls this hook, in this order: `down` → `up` → `smoke` → (on a failure) `diag` → `down`. The hook deploys the code of the cycle into a **trial target** (a sandbox in the development environment, or a local, single-machine cluster), produced at run time from the final deployment set — it does not touch the running instance of the shared development environment.

- **Input** (environment variables): `AS_CYCLE`, `AS_VERSION`, `AS_DIAG_DIR`, `AS_RESULT_DIR`, `AS_CI_RUN`.
- **Exit code:** `0` ok · `1` failed (it goes into the fix loop) · `3` not filled in (the installer's skeleton) · `4` environment error (stop, no fixing agent).
- **Filling it in:** `/as-project-setup deploy` — the project setup writes a draft from the project's deployment set, and tries it out with a trial run.

## What must not go here

A secret (a token, a password, a key) — secrets belong in `.alespec-secrets/`, the framework loads them from there into the environment of the hook. `secrets-check.py` warns about a literal that looks like a secret.

The detailed contract and two filled-in examples: the "Project conventions" page of the framework's documentation, the subsection "The trial deploy and `.alespec-hooks/sandbox.sh`".
