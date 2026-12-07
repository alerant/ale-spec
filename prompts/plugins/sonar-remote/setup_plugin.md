# sonar-remote — setup interview

You configure one `sonar-remote` instance (`.alespec-plugins/<instance>/config.json`, the
`plugin_settings` key). The plugin analyses the project on an **existing** Sonar server — a
company SonarQube, SonarCloud, or a server running under a path prefix (for example a Kubernetes
ingress at `https://k8s.example.com/sonar`) — and turns a failed Quality Gate into fixable items.
It neither starts, stops nor deletes anything on the server. (The framework's own local container
is the other plugin, `sonar-local`.)

Ask one question at a time. Explain each in one or two sentences, give a recommendation, and
accept the developer's answer. Write only the keys below; leave the framework fields (`run`,
`teardown`, `enabled`, `timeout`) to `/as-project-setup`. Propose values from the repository
(an existing `sonar-project.properties`, a `sonar { }` block in `build.gradle`, `pom.xml`
properties) and name where you found them.

## Questions

1. **The server's address** — four keys:
   - `scheme`: `https` (recommended) or `http`;
   - `host`: the bare host name, without scheme and path (for example `sonar.example.com`,
     `sonarcloud.io`);
   - `port`: leave it empty when it is the scheme's default (`https` 443, `http` 80); fill it only
     for a non-standard port (for example `8443`);
   - `path_prefix`: only if the server runs under a path, for example `/sonar` (then the address is
     `https://k8s.example.com:443/sonar`, and every Web API call goes under the prefix). Never put
     the prefix into `host` or `port`.
   Tip: `curl <scheme>://<host>:<port><path_prefix>/api/system/status` must answer `UP`.
2. **Project key** (`project_key`) — the key of the project on the server: every analysis goes
   here, on the developer's machine and in CI alike (the first analysis of a cycle is preceded by a
   baseline scan of the cycle's starting point; the rounds carry a label on the Activity page). On a
   server without branch analysis (Community) the project shows the running cycle's branch until it
   is merged. In CI of a paid edition it is a pull request analysis, so there the project must exist.
3. **Organization** (`organization`) — only for SonarCloud (or a server that asks for it); else
   leave it empty.
4. **The token's secret name** (`token_env`) — from the identifier question of `/as-project-setup` (always asked; the names are `<IDENTIFIER>_<NAME>`, no sequence number),
   ending `_TOKEN`: identifier `SONAR_REMOTE` → `SONAR_REMOTE_TOKEN`. Write only the **name** into
   the config, never the value. Tell the developer to put `SONAR_REMOTE_TOKEN=<token>` into
   `.alespec-secrets/local.env` themselves (open it in an editor — it is created if missing — and add the line) (generated on the Sonar UI: *My Account → Security*). Do
   not ask for the value, do not read it, do not write it anywhere. In CI the same name must be a
   secret of the CI platform, exported into the job; `SONAR_TOKEN` is accepted there as a fallback.
5. **Scanner command** (`scanner_command`) — the default runs the official scanner container:
   `{runtime} run --rm --network=host -e SONAR_TOKEN -v "{scan_dir}:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`.
   Placeholders the plugin fills in: `{sonar_url}`, `{sonar_key}`, `{scan_dir}` (the folder to
   scan — the project root, or a clean clone of the base commit for the baseline scan) and
   `{runtime}` (podman or docker). For Maven / Gradle propose `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`
   or `./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`. Never write
   the address, the key or a token value into it: the scanner gets the token in the `SONAR_TOKEN`
   environment variable. Project-side scanner settings (sources, tests, **the coverage report
   path**, exclusions) belong in `sonar-project.properties` or the build file — ask where they live. **The coverage report must come from the fast test command:** the plugin
   runs at `validate_scan`, right after the fast tests, so a report made later (a goal bound to
   `verify`, or the round's report step at its end) is missing or stale at the scan, and the
   new-code coverage condition fails. Propose it for the stack: Maven — the JaCoCo `report` goal
   bound to the `test` phase; Gradle — `test { finalizedBy jacocoTestReport }` with the XML report;
   pytest — `--cov --cov-report=xml`; Jest / Vitest — `--coverage` with `lcov`. If the build file
   does not exist yet, write it into the coverage line of the test framework section of
   `conventions.md`, so the first cycle builds it that way. The check below names a gap it sees.
6. **Where it runs** (`only_in_ci`, `skip_in_ci`) — both `false` by default (it runs on the
   developer's machine and in CI). The common company setup is `sonar-local` on the machine and
   `sonar-remote` in CI: then set `only_in_ci: true` here (and `sonar-local` keeps its default
   `skip_in_ci: true`). Outside the chosen place the plugin answers `SKIPPED` with the reason.
7. Rarely changed, mention only if asked: `blocking_severities` (default `BLOCKER`, `CRITICAL`,
   `MAJOR` — the severities that become items) and `analysis_wait` (seconds to wait for the
   server's processing, default 300).

## In CI

In CI (`CI=true`) the CI variables override the settings when set: `SONAR_HOST_URL`,
`SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`, and the token (`token_env`, or `SONAR_TOKEN`). The
analysis is a pull request analysis: the plugin adds `sonar.pullrequest.key / .branch / .base`
from `AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF` (the CI entry point exports them). On a SonarCloud
project the automatic analysis must be switched off.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means the server answers `UP` and accepts the token. On `FAIL_FATAL` show the message and
the instructions (an unreachable address, a missing or refused token) and offer to fix the
setting; with `only_in_ci: true` on the developer's machine the check only looks at the settings
(`SKIPPED`), the server is checked by the CI pre-check.

A `⚠ coverage:` part in the message is not a failure: the build file will not give the scan a
coverage report. Show it verbatim and offer the fix it names (a project change: as part of the
running cycle, or the `Coverage` line of `conventions.md` for the cycle that creates the build file).
