# Cycle 01: core — Plan questions

_As an answer the number and the letter are enough; `ok` = the proposal, `all ok` = the proposal for every open question._

- [x] Q01 — Do you approve these technical defaults of the code plan? — Why it matters: they fix names, versions and small design choices that the spec leaves open and that the downstream phases copy verbatim → approved as written (non-interactive test run: the answers of the run approve every confirmation step)
  1. Build: Maven, `groupId` `org.example.tariffchange`, `artifactId` `order-service`, version `0.1.0` (the content of `VERSION`), parent `spring-boot-starter-parent` `3.5.16` (the latest 3.x line, `conventions.md` says Spring Boot 3), Java 21 — a stable, current line of the decided stack.
  2. The request body of `POST /api/v1/orders` is read as a raw string and parsed with Jackson into a tree, not bound to a typed DTO — a typed DTO would turn `"customerId": 1001` into the string `"1001"` and would answer `415` for a content type other than JSON, both against FT-06.
  3. The `store` package keeps its own flat record `StoredOrder` and does not import the domain `Order` — the `Architecture` table lets `store` call nothing.
  4. Logging: the console writes JSON lines with the Spring Boot structured format `logstash`; the result lines are `ORDER_ACCEPTED`, `ORDER_FOUND`, `ORDERS_LISTED` (from the service) and `VALIDATION_FAILED`, `DUPLICATE_ORDER`, `ORDER_NOT_FOUND` (from the error handler) — one line per outcome, no phone number in the line.
  5. Formatting: `spotless-maven-plugin` with the default `googleJavaFormat`, its `check` goal bound to the `verify` phase — the integration command `mvn -q verify -Dgroups=integration` then enforces `spotless:check`; `mvn -q spotless:apply` formats.
  6. The `client` package exists in this cycle only as `package-info.java` (no class) — a Java package cannot be an empty folder in git.
  7. `GET /health` answers `200`, `text/plain`, body `OK`, from a controller in `api` that calls nothing.
  - proposal: all, because each item is a technical default without an effect on the behavior of the spec.
- [x] Q02 — What is the E2E test strategy of the cycle (the level of real infrastructure in the tests)? — Why it matters: it decides which test sections, environment preparation and run-table rows the test plan contains. → no E2E level in this cycle; the levels follow LLD section 7: unit (JUnit 5, AssertJ) for the input and duplicate rules, integration (`@SpringBootTest`, in-process) for the API; the Playwright API tests on devint are not planned (the trial has no environment), DoD-10 stays `[outside the cycle: …]` (answer of the non-interactive test run)
  - (a) a real containerized stack with a browser or API E2E
  - (b) partial mocking: `@SpringBootTest` in-process, no container, the peers (M2 and M3) not involved because they are not called yet
  - (c) full mocking only
  - proposal: (b), because the service has no outgoing call, no database and no deployment target, so there is nothing a container would add
- [x] Q03 — Do you approve these technical defaults of the test plan? — Why it matters: they fix file names, test names and small design choices that the spec and the LLD leave open and that the tasks copy verbatim → approved as written (non-interactive test run)
  1. Test files live under `src/test/java/org/example/tariffchange/order/<layer>/` and end in `Test.java`, which matches the `### Test file locations` globs of `conventions.md` (`src/test/java/**/*Test.java`); the class tag (`@Tag("unit")` or `@Tag("integration")`) decides the category.
  2. Every test carries `@DisplayName` that starts with its row id (`M1-1-03 second order for the same line returns 409`), as the LLD requires; the method name is `m1_1_03_…` in the same order.
  3. Integration tests use `@SpringBootTest` with `@AutoConfigureMockMvc`, `@DirtiesContext(classMode = AFTER_EACH_TEST_METHOD)` (every case starts with an empty store and the id `ORD-0001`) and a `@Primary` fixed `Clock` bean from the shared test configuration `FixedClockConfig`.
  4. WireMock is not added in this cycle: the build file belongs to the code plan, which keeps the test dependencies to `spring-boot-starter-test`, and nothing is called yet. The proof that M2 and M3 are not called uses a JDK `com.sun.net.httpserver.HttpServer` on a free port with a request counter; WireMock arrives with cycle 02, when M2 is called.
  5. Console and startup checks use `OutputCaptureExtension` (from `spring-boot-starter-test`); the test that needs the configured port `8080` uses `webEnvironment = DEFINED_PORT`.
  6. The `TS-NN` scenarios are the manual form of the cases (curl against the jar started locally); the automated evidence is the `TC-NN` tests.
  - proposal: all, because each item is a technical default without an effect on the behavior of the spec.
