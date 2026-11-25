# Setting up the Sonar plugin

← [Back to the main page](../../README.md) · [Page index](README.md)

Sonar (SonarQube / SonarCloud) is the framework's built-in code analyzer plugin. This page gives in one place what you need to know to set it up: when it runs, which setting lives where (the address, the project key, the token), what the plugin gives and what the project gives to the scanner command, how coverage gets into Sonar, what Sonar measures "new code" against, and what to do when it stops. The plugin model in general — the `plugin.json`, the hooks, the `result.json` — is on the [Plugins](plugins.md) page; the details of the verdict and of the fix loop are on the [Quality gates](quality-gates.md#sonar-as-a-built-in-plugin) page.

## When Sonar runs

Sonar runs if the project's code analyzer is Sonar. That takes three things in `conventions.md`:

```markdown
## Static and security checks

| Check | Command | Failure | Phase |
|---|---|---|---|
| sonar | `<the scanner command, with the {sonar_url} and {sonar_key} placeholders>` | `plugin: sonar` | validate |

## Code analysis

- **Code analyzer:** `sonar`

## Sonar quality check

- **Sonar mode in cycle:** `local`
- **Sonar mode in CI:** `n/a`
- …
```

- the `sonar` row of the static table, with the `plugin: sonar` verdict and the `validate` phase (the Sonar plugin allows no other phase);
- the `Code analyzer` field of the `## Code analysis` section, which names this row;
- the `## Sonar quality check` section — this is **the Sonar plugin's own section**: its template belongs to the plugin, it stands only when Sonar is bound, and only the plugin reads it.

The row runs in the static layer of the validation round (`/as-validate`, `/as-validate-quick-flow`, the PR round), after the quick tests and before the heavy tests.

## How the setup goes

Sonar is bound by `/as-project-setup`: at the code analyzer question you choose Sonar (or later: `/as-project-setup sonar`), and the setup interview of the Sonar plugin follows. The interview asks three questions:

1. **Who manages the Sonar server?** If there is no central server and you do not ask for a persistent, token-based local Sonar, the answer is `local` — the framework manages it. Every other server is `remote`.
2. **Where do the scanner settings live?** `sonar-project.properties`, `pom.xml`, a `build.gradle` `sonar { }` block, or the switches of the scanner command.
3. **Are there special settings?** Exclusions, **the path of the coverage report**, Quality Gate or profile, language version.

With centralized SDD (`SDD mode: centralized`) a fourth question comes too: what Sonar should run in the PR round in the central CI.

The interview writes these:

| where | what |
|---|---|
| the static table | the `sonar` row, with a scanner command fitted to the project's stack |
| `## Code analysis` | `Code analyzer: sonar` |
| `## Sonar quality check` | the two mode fields, the location of the scanner settings and the special settings |
| `.alespec-env/sonar.env` | the non-secret data (address, port, project key, in `local` mode the name of the container and of the volume) |
| `.alespec-secrets/` | nothing — you write the token in yourself (in `remote` mode) |

The closing gate (`static-checks.py --check`) reports missing data with its name and its place. The proposals come from the repository (from the build files, from an existing `sonar-project.properties`); the interview names an existing scanner setting, it does not rewrite it.

## The three modes

The `Sonar mode in cycle` field is for the analysis that runs on the developer's machine (the cycle, and the PR round run on the machine too):

| mode | what it means | what it needs |
|---|---|---|
| `local` | **the framework manages the server**: one own container per project, labelled `ale-spec.managed=local` (`docker.io/library/sonarqube:community`), with a persistent named volume, only on `127.0.0.1:<port>`, without a token. The validation starts it (creates it if there is none) and stops it at the end — only the one it started. | `podman` or `docker`; `.alespec-env/sonar.env` (`SONAR_PORT`, `SONAR_PROJECT_KEY`) |
| `remote` | **every server the framework does not manage**: a company SonarQube, SonarCloud, or your own persistent, token-based container on your machine. The framework neither starts nor stops it. | the address (`SONAR_SCHEME`, `SONAR_HOST`, and if it is not the scheme's default, `SONAR_PORT`; with a path prefix `SONAR_PATH`), `SONAR_PROJECT_KEY` and `SONAR_TOKEN` |
| `none — <who, when>` | Sonar does not run in the run (`sonar: not running — …`); not a failure, but not a green Quality Gate either. Only on the user's explicit instruction, with the reason. | — |

The `Sonar mode in CI` field is for the PR round run in the central CI: `remote` · `local` · `none` · `undecided`, and `n/a` if the PR round does not run in the central CI. The two fields are independent. **Which one applies in a run:** in the central CI the CI field, in every other run (the `--local` round of the CI entry too) the cycle field. The `undecided` value of the CI field stops only the pre-check of the central CI; on the developer's machine it is a warning.

**An unlabelled local Sonar** (for example a `sonarqube` container started by hand earlier) cannot be used in `local` mode — the framework never starts, stops or deletes such a container. If you want to use it, take it as `remote`, with a token; if you leave it to the framework, in `local` mode it gets a separate container of its own.

## Where each setting lives

| setting | where | when it is needed | meaning |
|---|---|---|---|
| `Sonar mode in cycle` | `conventions.md`, `## Sonar quality check` | always | `local` · `remote` · `none — <who, when>` |
| `Sonar mode in CI` | same place | with centralized SDD | `remote` · `local` · `none` · `undecided`; otherwise `n/a` |
| `SONAR_MODE` | `.alespec-env/sonar.env` | if present | must match the value of `Sonar mode in cycle` — a mismatch is `exit 2` |
| `SONAR_SCHEME`, `SONAR_HOST`, `SONAR_PORT` | `.alespec-env/sonar.env` | `remote`: the scheme and the host, the port only if it is not the scheme's default (`https` → 443, `http` → 80); `local`: the port | the address: `<scheme>://<host>:<port>` |
| `SONAR_PATH` | `.alespec-env/sonar.env` | `remote`, if the server runs under a path prefix | the prefix, for example `/sonar` — the address is then `<scheme>://<host>:<port>/sonar`; the slashes do not matter; it does not count in `local` mode |
| `SONAR_PROJECT_KEY` | `.alespec-env/sonar.env` | `local`, `remote` | the base key — on your machine it becomes `<key>-cycle-NN` per cycle |
| `SONAR_ORGANIZATION` | `.alespec-env/sonar.env` | if the server asks for it (SonarCloud) | the plugin appends it to the command as `-Dsonar.organization` |
| `SONAR_CONTAINER`, `SONAR_VOLUME` | `.alespec-env/sonar.env` | `local` | the name of the framework's container and volume (by default `ale-spec-sonar-<repo>` and `ale-spec-sonar-<repo>-data`) |
| `SONAR_TOKEN` | in a file of `.alespec-secrets/` (`SONAR_TOKEN=…`), or an environment variable | `remote` only | the authentication |
| `SONAR_HOST_URL` | environment variable | optional | if set, it overrides the address formed from `SONAR_SCHEME` / `SONAR_HOST` / `SONAR_PORT` |

**The two folders:**

- `.alespec-env/` — **tracked**, it goes into the repository: the non-secret data. If a secret-named variable (`*_TOKEN`, `*_PASSWORD`) stands in it, the loader warns.
- `.alespec-secrets/` — **gitignored** (on Claude Code `permissions.deny` guards it too): the secrets. Apart from `README.md`, every file in it consists of `NAME=value` lines, for example `.alespec-secrets/sonar.env`.

**The loading order:** environment variable → `.alespec-secrets/` → `.alespec-env/`. So an `export SONAR_TOKEN=…` overrides every file. The loader reads the files as text (it does not `source` them), it prints the name, never the value.

### The address and the project key

**Do not write an address or a key** into the scanner command: the `{sonar_url}` and `{sonar_key}` placeholders stand in it, and the plugin fills them in according to the run.

| run | address | key |
|---|---|---|
| on your machine, `local` | `http://127.0.0.1:<SONAR_PORT>` | `<SONAR_PROJECT_KEY>-cycle-NN` |
| on your machine, `remote` | the address of `.alespec-env/sonar.env` (with the `SONAR_PATH` prefix) | `<SONAR_PROJECT_KEY>-cycle-NN` |
| in the central CI, `remote` | the job's `SONAR_HOST_URL` variable | the job's `SONAR_PROJECT_KEY` variable — **constant**, without a suffix; PR analysis |

A written-in address (for example `-Dsonar.host.url=http://127.0.0.1:9100`) would analyze to the wrong server in the central CI — the run stops there.

### The token

- The scanner reads it from the `SONAR_TOKEN` **environment variable**. With a scanner running in a container the variable has to be passed without a value: `-e SONAR_TOKEN`. **The value of the token never goes into the command** (not as `-Dsonar.token=<value>` either).
- The plugin uses the same token to query the Quality Gate and the findings.
- In `local` mode there is no token: the framework's container accepts analyses without one. If the command still gets a token in `local` mode, the plugin warns — a token meant for another server would give `401` there.

### Password

**There is no password setting**: towards Sonar the framework authenticates with a token only. If your server has only a user name and a password, generate a token on the Sonar UI (*My Account → Security*), and give that.

There is one exception, and only on the framework's own container (`local`): with SonarQube's factory `admin:admin` account the framework

- allows token-less analysis (the `scan` and `provisioning` rights of the `Anyone` group), if it is not allowed yet;
- deletes the cycle's `<key>-cycle-NN` project when the cycle is closed.

If you change the admin password on this container, the check of the token-less access stops with an environment error (`ENV`), and the deletion of the key becomes a warning line.

### The central CI (`Sonar mode in CI: remote`)

On this branch **every piece of data comes from the CI job's environment** — the files of the repository (`.alespec-env/`, `.alespec-secrets/`) do not count here, so a forgotten CI variable does not silently send the analysis to the address of the developer's machine:

| variable | where (on GitHub) | mandatory |
|---|---|---|
| `SONAR_HOST_URL` | *Settings → Secrets and variables → Actions → Variables* | yes |
| `SONAR_PROJECT_KEY` | same place | yes |
| `SONAR_ORGANIZATION` | same place | if the server asks for it (SonarCloud) |
| `SONAR_TOKEN` | *… → Secrets* | yes |

The plugin appends the three PR switches (`sonar.pullrequest.key`, `.branch`, `.base`) to the command itself, from the values of `AS_PR_ID`, `AS_HEAD_REF` and `AS_BASE_REF`. The project must already exist on the server with the constant key, and automatic analysis must be switched off on a SonarCloud project. The details and the pipeline samples: [Centralized CI — Sonar in the central CI](centralized-ci.md#sonar-in-the-central-ci).

## The scanner command: what the plugin gives, what the project gives

The plugin is language-independent: it neither knows nor checks the language settings.

| who gives it | what |
|---|---|
| **the plugin** | the address and the key (the two placeholders), the organization, in the central CI the three PR switches, in `local` mode `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion`; the evaluation of the Quality Gate |
| **the project** | where the sources and the tests are, the compiled classes, the path of the coverage report, the exclusions, the language version — Sonar's own `sonar.*` settings |
| **the Sonar server** | the Quality Gate (for example the coverage threshold on new code) and the Quality Profile (which rules are active) |

The project-side settings can stand in three places — the `Scanner settings location` field of the Sonar section says which one: in the command of the `sonar` row (`-D…` switches), in `sonar-project.properties`, or in the build file. `/as-project-setup` proposes the command from the structure of the repository; that is a proposal, not a per-language, machine-checked recipe — after the setup it is worth running the row once by hand ([below](#a-manual-trial)).

**Python** — with a scanner container, the switches in the command:

```text
podman run --rm --network=host -e SONAR_TOKEN -v "$PWD:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url} -Dsonar.sources=src -Dsonar.tests=tests -Dsonar.python.version=3.12 -Dsonar.python.coverage.reportPaths=coverage.xml
```

**Java, Maven** — the command is `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` (in `remote` mode with `-Dsonar.token=$SONAR_TOKEN`: the name of the variable, not its value), the settings in `pom.xml`:

```xml
<properties>
  <sonar.coverage.jacoco.xmlReportPaths>target/site/jacoco/jacoco.xml</sonar.coverage.jacoco.xmlReportPaths>
  <sonar.exclusions>**/generated/**</sonar.exclusions>
</properties>
```

**Java, Gradle** — the command is `./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`, the settings in `build.gradle`:

```groovy
plugins { id "org.sonarqube" version "<version>" }
sonar {
  properties {
    property "sonar.coverage.jacoco.xmlReportPaths", "build/reports/jacoco/test/jacocoTestReport.xml"
  }
}
```

**Java, with `sonar-scanner-cli`** — here `sonar.java.binaries` (for example `target/classes`) is mandatory: the Java analysis looks at the compiled classes too.

**Node.js / TypeScript** — with a scanner container, the settings in `sonar-project.properties`:

```properties
sonar.sources=src
sonar.tests=src
sonar.test.inclusions=**/*.test.ts,**/*.spec.ts
sonar.exclusions=**/node_modules/**,dist/**
sonar.javascript.lcov.reportPaths=coverage/lcov.info
```

On a machine with SELinux the volume should be `":/usr/src:z"`.

## Tests and coverage

**Sonar does not run tests.** It is a static analyzer: it reads the code, and loads the reports *already produced* by the tests. Which tests run is decided by the framework, from the test execution table of `conventions.md`.

The order of a validation round:

1. **quick tests** — the commands of the test table; if a command also writes a coverage report, it is produced here;
2. **static layer** — the `sonar` row: the scanner reads the sources and the *finished* report;
3. **heavy tests** — they run after Sonar, so their coverage does not get into Sonar.

So coverage is decided in two places, and the two must match:

- **the test command writes** the report (the test table, not the Sonar row) — for example `python3 -m pytest --cov=src --cov-report=xml:coverage.xml`, `mvn test jacoco:report`, `jest --coverage`;
- **the Sonar setting reads** it — `sonar.python.coverage.reportPaths`, `sonar.coverage.jacoco.xmlReportPaths`, `sonar.javascript.lcov.reportPaths`.

If the report is missing or on the wrong path, Sonar sees `0%` coverage: the coverage condition of the Quality Gate fails, and the validation gets a `Sonar QG: new_coverage …` item. The plugin does not look at whether the report exists and is fresh — an old report that was not rewritten is loaded too.

**A scanner in a container and absolute paths.** The scanner container sees the project as `/usr/src`. If the coverage report holds the machine's absolute paths (the XML report of `coverage.py` does by default), the scanner does not find the files, and the coverage is missing — the scanner's log warns about it. In a Python project the fix is the relative path: in `.coveragerc` under `[run]` `relative_files = True`, in `pyproject.toml` under `[tool.coverage.run]` `relative_files = true`.

## "New code" and earlier runs

The plugin does not remember: in every run it reads the Quality Gate and the findings of **the analysis just uploaded** (it waits until the server has processed it). The history lives on the Sonar server, and that decides what the Quality Gate measures against:

- **A separate project per cycle.** On your machine the key is `<key>-cycle-NN`: within a cycle the analyses of the rounds build on each other, between cycles there is no continuity.
- **`local` mode — base scan.** Before the first analysis of the cycle the plugin runs a base scan on the starting point of the cycle (the commit shared with the main branch), in a standalone local clone. Every `local` scan runs with `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion`, so "new code" is exactly the change of the cycle. The store is persistent, so the base scan runs once per cycle (if the key already exists, it is skipped). The clone of the base scan has no coverage report — that is fine, only the starting state is needed there. When the cycle is closed, the plugin deletes the cycle's key.
- **`remote` mode — the server's setting decides.** There is no base scan; the definition of "new code" comes from the server. **The very first analysis of the cycle runs on a new project, without a reference point: the conditions on new code (coverage, for example) are empty then, and the Quality Gate can be green.** The later rounds measure according to the server's setting. In `remote` mode the framework does not delete the cycle's key — you can delete trial projects by hand on the Sonar UI.
- **The central CI — PR analysis.** With a constant key; the reference point is the analysis of the main branch on the server, which the project's own CI has to produce — the framework does not analyze the main branch.

The framework itself follows not the coverage but **the failed items** from round to round: every item gets a stable identifier (`Sonar: <rule> <file>:<line> (<SEVERITY>)`, `Sonar QG: <condition>`), and if the same item comes back after the fix, the fix loop stops after the fixed limit ([The self-healing loops](self-healing-loops.md)).

## The verdict

The verdict of the Sonar row stands in the round's folder: `round-NN/plugins/sonar/result.json`, with the report next to it, `sonar-report.md` (the Quality Gate status, the failed conditions, the open findings by severity).

| verdict | when |
|---|---|
| `PASS` | the Quality Gate is `OK` (a `MINOR` / `INFO` finding does not block) |
| `FAIL` | a `BLOCKER` / `CRITICAL` / `MAJOR` finding (one `Sonar: …` item each), or a failed Quality Gate without a blocking finding (a `Sonar QG: …` threshold item) — the items go to `as-implement-fixer` |
| `SKIPPED` | the mode field of the run is `none` — not a failure |
| `STOP` | a configuration error: a missing address, key, token, a missing or unknown mode field — `/as-project-setup sonar` |
| `ENV` | an environment error: the server cannot be reached, the container does not start, the scanner returns a non-zero code — the fix loop does not fix it |

The fixer also gets the plugin's fix guide: switching a rule off, silencing a line with `NOSONAR` or weakening the Sonar configuration is not a fix. The details: [Quality gates — Sonar as a built-in plugin](quality-gates.md#sonar-as-a-built-in-plugin).

## A manual trial

After the setup, even without a cycle (the examples use the Claude Code path; on another platform the platform's scripts folder):

```bash
S=.claude/scripts
python3 $S/plugin_loader.py show sonar                       # is the plugin visible
python3 $S/static-checks.py --check                          # are the mode and its data in order
python3 $S/plugins/command/sonar/hooks/sonar_common.py reachable conventions.md   # can the server be reached with the token
python3 $S/static-checks.py --round-dir test-runs/sonar-trial --cycle cycle-01 --only sonar
cat test-runs/sonar-trial/plugins/sonar/result.json
python3 $S/static-checks.py --teardown                       # local: stops the container if this run started it
python3 $S/static-checks.py --forget-cycle cycle-01          # local: deletes the cycle-01 key
```

The trial creates the `<key>-cycle-01` project on the server; in `remote` mode delete it by hand, or give a cycle name you will use anyway.

The shared module of the Sonar plugin (`hooks/sonar_common.py`) gives a manual command line too:

| command | what it is for |
|---|---|
| `sonar_common.py mode conventions.md` | the value of `Sonar mode in cycle` |
| `sonar_common.py check conventions.md` | the section, the mode and the data of the mode |
| `sonar_common.py effective-mode [--ci] conventions.md` | which field applies in this run |
| `sonar_common.py reachable conventions.md` | can the server be reached (with the token) |
| `sonar_common.py ensure-local conventions.md` · `stop-local conventions.md` | `local`: starting and stopping the framework's container |
| `sonar_common.py init-local --project-key <key> [--port <port>]` | `local`: a free port (9100–9399) and `.alespec-env/sonar.env` |
| `sonar_common.py delete-key --cycle <cycle>` | `local`: deleting the cycle's key |

## When it stops

| symptom | cause | what to do |
|---|---|---|
| `ENV`: "the `remote` Sonar runs on the local machine (…), but cannot be reached" | In `remote` mode the address points to your own machine, and Sonar is not running. The framework would not be starting its own, so it does not touch it. | Start it (`podman start <container>` or `docker start <container>`), wait for `UP` (`/api/system/status`), and run again. If you would leave it to the framework: `/as-project-setup sonar`, `local` mode. |
| `STOP`: missing `SONAR_TOKEN`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME` or `SONAR_PROJECT_KEY` | In `remote` (or `local`) mode a mandatory piece of data is missing; the output gives its name and its place. | Fill it in at the named place: the token into `.alespec-secrets/`, the rest into `.alespec-env/sonar.env`. |
| `STOP`: `SONAR_MODE` differs from the value of `Sonar mode in cycle` | `.alespec-env/sonar.env` and `conventions.md` say different things. | Align them — or run the setup again: `/as-project-setup sonar`. |
| `ENV`: the framework's container does not start — an unlabelled container with the same name | A container not created by the framework holds the name; the framework does not touch it. | Give another name (`SONAR_CONTAINER` in `.alespec-env/sonar.env`), or use the existing one as `remote`, with a token. |
| `ENV`: the framework's container demands authentication | Token-less access cannot be switched on on the `local` container (for example the admin password was changed). | If the container's content is not needed, delete it together with its volume (the framework creates it again), or take it as `remote`, with a token. |
| `ENV`: the server cannot be reached, or the API gives `404`, although in the browser Sonar lives at `…/sonar` | The server runs under a path prefix, but the address stands without it. | Write into `.alespec-env/sonar.env`: `SONAR_PATH=/sonar` (do not write a prefix into the port or the host). |
| `ENV`: no `podman` / `docker` | `local` mode needs a container runner. | Install one, or use a `remote` server. |
| `FAIL`: `Sonar QG: new_coverage …`, although there are tests | Sonar does not see the coverage: the test command writes no report, writes it to another path than where Sonar looks, or with absolute paths. | See above: [Tests and coverage](#tests-and-coverage). |
| in `remote` mode the cycle's first round is green, the second fails | The first analysis had no reference point, the "new code" conditions were empty. | This follows from the server's "new code" setting ([above](#new-code-and-earlier-runs)); the second round already measures. |
| `404` for the project in the central CI | In `remote` CI mode the project must exist with the constant key; a private project gives `404` to an unauthorized request too. | Check `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` and the token's rights. |
| `STOP` on the old field names (`Sonar mode`, `Sonar in CI`) | `conventions.md` is left over from an old format. | `/as-project-setup update`. |

More symptoms: [Troubleshooting](troubleshooting.md).

## See also

- [Plugins](plugins.md) — the plugin model: the `plugin.json`, the hooks, the `result.json`, a code analyzer of your own;
- [Quality gates](quality-gates.md#code-analysis) — code analysis in the validation, the details of Sonar's verdict;
- [Centralized CI](centralized-ci.md#sonar-in-the-central-ci) — Sonar in the PR round, the CI variables;
- [conventions.md — Project conventions](conventions.md) — the static table and the `## Code analysis` section;
- [The self-healing loops](self-healing-loops.md) — how a Sonar item becomes fix work.
