# gitleaks — setup interview

You configure one instance of the `gitleaks` factory plugin (`.alespec-plugins/<instance>/config.json`,
the `plugin_settings` key). The instance scans for secrets (tokens, keys, passwords) with Gitleaks in a
container (podman, else docker): the working tree and the commits of the cycle. Every finding is a
fixable item — the fix is to remove the secret AND rotate it. The secret value never goes into the
answer or the output folder. Explain each question in one or two sentences, give a recommendation, and
accept the developer's answer. Leave the framework fields (`run`, `teardown`, `enabled`, `timeout`) to
`/as-project-setup`; the default binding is `validate_scan`, priority 25.

## Questions

1. **Container runtime** (`runtime`) — `auto` (podman, then docker) by default; name one only if both
   are installed and the project needs a specific one.
2. **Rules** (`config`) — optional: the path of a `.gitleaks.toml` in the project (extra rules, an
   allowlist for known test fixtures). Empty by default: Gitleaks' own rules (it also reads a
   `.gitleaks.toml` in the project root). Recommend an allowlist only for deliberate, documented test
   values — never to silence a real secret.
3. **Commit history** (`scan_commits`) — `true` by default: the commits of the cycle are scanned too,
   because a secret that reached a commit is compromised even if a later commit removed it. `false`
   only if the project scans its history elsewhere.
4. **Image** (`image`) — `docker.io/zricethezav/gitleaks` by default; a company mirror if the project
   cannot pull from Docker Hub.
5. **Local tool instead of a container** (`command`) — optional: a shell command (for example a local
   `gitleaks` call) that writes the JSON report to the path in `AS_GITLEAKS_REPORT`; the mode is in
   `AS_GITLEAKS_MODE` (`dir` or `git`), the commit range in `AS_GITLEAKS_LOG_OPTS`.

No secret is needed.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means a container runtime is found (or a custom command is set). On `FAIL_FATAL`, show the
message and the instructions (install podman or docker, or set `command`).
