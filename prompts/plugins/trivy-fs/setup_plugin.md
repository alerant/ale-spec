# trivy-fs — setup interview

You configure one instance of the `trivy-fs` factory plugin (`.alespec-plugins/<instance>/config.json`,
the `plugin_settings` key). The instance scans the project's dependencies for known vulnerabilities
with Trivy (`trivy fs`, vulnerabilities only) in a container (podman, else docker), from the lock
files. A vulnerability at or above the threshold — by default only one that already has a fixed
version — is a fixable item: the fix is the upgrade. Explain each question in one or two sentences,
give a recommendation, and accept the developer's answer. Leave the framework fields (`run`,
`teardown`, `enabled`, `timeout`) to `/as-project-setup`; the default binding is `validate_scan`,
priority 40.

## Questions

1. **Threshold** (`threshold`) — `high` by default (`critical` · `high` · `medium` · `low` · `unknown`).
   A lower threshold means more fix rounds.
2. **Only fixable vulnerabilities** (`ignore_unfixed`) — `true` by default: a vulnerability without a
   fixed version cannot be fixed by an upgrade, so it goes into the report only. `false` if the
   project wants to stop on those too (then a human decides about each).
3. **Skipped folders** (`skip_dirs`) — vendored or generated trees that are not the project's
   dependencies (for example `examples/`, `test/fixtures/`). Never skip the project's own lock files
   to get green.
4. **Database cache** (`cache_volume`) — the named container volume of Trivy's vulnerability database
   (default `alespec-trivy-cache`): the database is downloaded once, then reused. Empty: no cache.
5. **Container runtime and image** (`runtime`, `image`) — `auto` and `docker.io/aquasec/trivy` by
   default; a company mirror if the project cannot pull from Docker Hub.
6. **Local tool instead of a container** (`command`) — optional: a shell command (for example a local
   `trivy fs --scanners vuln --format json --output "$AS_TRIVY_REPORT" .`) that writes the Trivy JSON
   report to the path in `AS_TRIVY_REPORT`.

No secret is needed. Trivy downloads its database from the network on the first run.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means a container runtime is found (or a custom command is set). On `FAIL_FATAL`, show the
message and the instructions (install podman or docker, or set `command`).
