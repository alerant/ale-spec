Answers to the core questions (the input is the M1 order-service LLD in `docs/test-LLD.md`; the repository has no code yet):
- git: yes (already initialised, branch `main`); branch-name template: the default `feature/cycle-NN-<name>`; commit format: the framework default; git provider: GitHub, repository `alerant/ale-spec-test` (`origin`); merge strategy: squash through a pull request.
- Tech stack: Java 21, Spring Boot 3 (web), Maven (`mvn`), a single service module; package `org.example.tariffchange.order` (`api`, `domain`, `client`, `store`); port 8081; environment variables `ELIGIBILITY_SERVICE_URL` (`http://localhost:9002`), `ELIGIBILITY_SERVICE_TIMEOUT_MS`, `PRICING_SERVICE_URL` (empty by default), `PRICING_SERVICE_TIMEOUT_MS`. No container build in these cycles.
- Test stack: JUnit 5 and AssertJ (unit), `@SpringBootTest` with WireMock in-process (integration, files from `mocks/`), Playwright API tests (E2E on devint — not run in these cycles).
- Test execution: category `unit` (quick type, local, `mvn -q test -Dgroups=unit`), category `integration` (local, `mvn -q verify -Dgroups=integration`); test files `src/test/java/**/*Test.java`; every test name starts with its row id (`M1-1-03 …`).
- Quick checks (the `command` instances of the `implement_check` anchor): `mvn -q -DskipTests compile`.
- Plugins: none beyond what the setup creates without asking; disable any Sonar instance (`./alespec plugin disable <instance>`).
- References: the LLD is `docs/test-LLD.md` (master copy in Confluence, see its header); no HLD file in the repository.

Answer to the table of proposed values — approved with these values:
- T01 Architecture: layered — `api` → `domain` → `store` / `client`, as in LLD section 9.
- T02 Test reporting: the Maven Surefire report (JUnit XML under `target/surefire-reports/`).
- T03 Review and merge: PR submission yes.
- T04 Skipping the PR round: no.
- T06 Dev deploy: `not-needed — the trial has no devint environment`; every deploy field `—`; the cycle-end dev test: no.
- T07 Trial deploy: status `not-needed — the trial has no environment`, mode `—`.
- T09 HTTPS everywhere: no — a local service; the M2 and M3 mocks run on `http://localhost`. Local certificates: the framework's `local-tls.py` (not used).
- T10 Ale-spec issue reporting: target local; project code `M1O`.
- T11 Versioning: initial version 0.1.0 in `VERSION`; the native version file is `pom.xml`, synced by the framework's default command.
- T12 API guideline, references: none.
- T13 .gitignore: yes, add `test-runs/` and `target/`.
- T14 Deploy conditions: none; dev-deploy validation: no.
- T15 Support code: `mocks/**` (the WireMock files of M2 and M3).
