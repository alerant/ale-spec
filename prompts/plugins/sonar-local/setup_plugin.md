# sonar-local — setup interview

You configure one `sonar-local` instance (`.alespec-plugins/<instance>/config.json`, the
`plugin_settings` key). This is the default code analysis instance (`01-sonar-local`): the plugin
runs the framework's own SonarQube container for the project — labelled `ale-spec.managed=local`,
with a persistent volume, reachable only on `127.0.0.1`, without a token — starts it when the
validation needs it and stops it at the end (`teardown` at `after_validate`, which also deletes
the cycle's Sonar project). It needs **podman or docker** on the machine. (An existing server — a
company SonarQube, SonarCloud — is the other plugin, `sonar-remote`.)

Ask one question at a time. Explain each in one or two sentences, give a recommendation, and
accept the developer's answer. Write only the keys below; leave the framework fields (`run`,
`teardown`, `enabled`, `timeout`) to `/as-project-setup`. There is **no secret** for this plugin:
the local container accepts analyses without a token. You never ask for a port or a container
name: the plugin picks a free port (9100–9399) and the names on its first run, and remembers them
in the project's `.alespec-env/local/<instance>.json` (machine state, not the config; the folder hides itself from git).

## Questions

1. **Container runtime** (`runtime`) — `auto` (podman, then docker; recommended), `podman` or
   `docker`. If neither is installed, say it now and offer the two ways: install podman (or
   docker), or use `sonar-remote` with an existing server instead.
2. **Project key** (`project_key`) — the base key; every cycle gets its own Sonar project,
   `<project_key>-cycle-NN`. Empty means the project folder's name. Propose the key of an existing
   `sonar-project.properties` if there is one.
3. **Scanner command** (`scanner_command`) — the default runs the official scanner container:
   `{runtime} run --rm --network=host -v "{scan_dir}:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`.
   Placeholders the plugin fills in: `{sonar_url}`, `{sonar_key}`, `{scan_dir}` (the project root,
   or a clean clone of the cycle's base commit for the baseline scan) and `{runtime}`. For Maven /
   Gradle propose `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` or
   `./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`. Never write an
   address, a key or a token into it. The plugin adds `-Dsonar.scm.disabled=true` and a fixed
   `sonar.projectVersion` itself (so that "new code" is exactly the cycle's change). Project-side
   scanner settings (sources, tests, **the coverage report path**, exclusions) belong in
   `sonar-project.properties` or the build file — ask where they live. **The coverage report must come from the fast test command:** the plugin
   runs at `validate_scan`, right after the fast tests, so a report made later (a goal bound to
   `verify`, or the round's report step at its end) is missing or stale at the scan, and the
   new-code coverage condition fails. Propose it for the stack: Maven — the JaCoCo `report` goal
   bound to the `test` phase; Gradle — `test { finalizedBy jacocoTestReport }` with the XML report;
   pytest — `--cov --cov-report=xml`; Jest / Vitest — `--coverage` with `lcov`. If the build file
   does not exist yet, write it into the coverage line of the test framework section of
   `conventions.md`, so the first cycle builds it that way. The check below names a gap it sees.
4. **Where it runs** (`skip_in_ci`) — `true` by default: in CI the plugin answers `SKIPPED` (a CI
   runner rarely has a container runtime with enough memory; CI usually analyses with
   `sonar-remote`, `only_in_ci: true`). Set it to `false` only if the CI runner can run podman or
   docker-in-docker; there the baseline scan runs in every run.
5. Rarely changed, mention only if asked: `image` (default `docker.io/library/sonarqube:community`),
   `blocking_severities` (default `BLOCKER`, `CRITICAL`, `MAJOR`), `startup_timeout` and
   `analysis_wait` (seconds, default 300 each).

An **unlabelled** Sonar container already on the machine (for example a hand-started `sonarqube`)
is never started, stopped or deleted by the plugin; if the developer wants to use it, it is a
`sonar-remote` instance with a token.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means podman or docker is installed and the settings are complete; the container itself is
created on the first validation (the image is pulled then — it may take minutes). On `FAIL_FATAL`
show the message and the instructions (install podman / docker, or switch to `sonar-remote`).

A `⚠ coverage:` part in the message is not a failure: the build file will not give the scan a
coverage report. Show it verbatim and offer the fix it names (a project change: as part of the
running cycle, or the `Coverage` line of `conventions.md` for the cycle that creates the build file).
