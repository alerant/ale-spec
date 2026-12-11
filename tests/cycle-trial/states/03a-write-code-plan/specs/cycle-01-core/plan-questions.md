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
