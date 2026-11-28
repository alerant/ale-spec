# semgrep — setup interview

You configure one `semgrep` instance (`.alespec-plugins/<instance>/config.json`, the
`plugin_settings` key). The plugin runs Semgrep in a container (podman or docker) over the
project root, writes SARIF into its `out_dir`, and turns every finding at or above the threshold
into a fixable item. Explain each question in one or two sentences, give a recommendation, and
accept the developer's answer. Write only the keys below; leave the framework fields (`run`,
`teardown`, `enabled`, `timeout`) to `/as-project-setup`.

## Questions

1. **Container runtime** (`runtime`) — `auto` (podman, then docker), `podman` or `docker`.
   Recommendation: `auto`. If neither is installed, say so now: the scan cannot run without one
   (or without a `command`, question 6).
2. **Rulesets** (`config`) — one or more Semgrep registry rulesets or local rule files
   (a list). Default: `p/owasp-top-ten`. Suggest a language pack next to it if the project
   is mainly one language (for example `p/python`, `p/javascript`, `p/java`).
3. **Threshold** (`threshold`) — `critical` · `high` · `medium` · `low` · `info`. Findings at or
   above it are fixable items (the validate fixer loop works on them); the rest only appear in
   the report. Default and recommendation: `high`. A lower threshold means more fix rounds.
4. **Excluded paths** (`exclude`) — paths or globs Semgrep should skip (generated code, vendored
   libraries, test fixtures). Default: none. Never suggest excluding source code to make the scan pass.
5. **Image** (`image`) — default `docker.io/semgrep/semgrep`. Change it only for a private
   registry mirror or a pinned version (for example `docker.io/semgrep/semgrep:1.90.0`).
6. **Custom scan command** (`command`) — optional; leave empty to use the container. When set,
   it replaces the container call: a shell command run in the project root that must write SARIF
   to the file named by the `AS_SEMGREP_SARIF` environment variable (`AS_SEMGREP_CONFIG` holds
   the rulesets). Example: `semgrep scan --config $AS_SEMGREP_CONFIG --sarif --output "$AS_SEMGREP_SARIF" .`
   for a locally installed semgrep.

The default binding is `validate_scan` (priority 30). In CI the runner needs podman or docker too;
a CI runner without them gets `FAIL_FATAL` with instructions.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means a container runtime (or the custom command) is available. On `FAIL_FATAL`, show the
message and the instructions to the developer and offer to fix the setting; the image itself is
pulled on the first scan, not during the check.
