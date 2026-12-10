> **Covered:** up to cycle-01 · **Last updated:** cycle-01 (2026-12-10) · **Generator/scope:** how order-service is built and runs: components and layers, build, test commands, run, configuration, technical contracts (verbatim from spec.md, DS23) and environment coordinates (verbatim from plan.md, DS25); source: pom.xml, src/, application.yml, the closed cycle-01 spec.md and plan.md.

# order-service — Architecture (how it is built and runs)

> Operational overview: [system-overview.md](./system-overview.md) · deviations: [design-drift.md](./design-drift.md) · change log: [CHANGELOG.md](./CHANGELOG.md)

## Overview

order-service is one Spring Boot 3 web application on Java 21, built with Maven, running as one process. Its package is `org.example.tariffchange.order`. The code has four layers and a bootstrap part outside them. The processing model is synchronous request-response. Cycle 01 has no database, no broker, no container and no deployment target: the service is built and run on the developer machine.

## Components and layers

| Part | Code (under `src/main/java/org/example/tariffchange/order/`) | Responsibility | May call (conventions.md) | Calls in cycle 01 |
|---|---|---|---|---|
| api | `api/`: OrderController, HealthController, OrderResponse, ProblemBody, ApiExceptionHandler | REST endpoints, JSON shapes, error answers | domain | domain |
| domain | `domain/`: Order, OrderStatus, OrderRules, OrderService, ValidationException, DuplicateOrderException, OrderNotFoundException | input rules, duplicate rule, create, get and list use cases | store, client | store |
| store | `store/`: OrderStore, StoredOrder | in-memory order map and the id counter | nothing | nothing |
| client | `client/`: package-info only | the layer for the M2 and M3 clients, empty until cycle 02 | nothing | nothing |
| bootstrap | the root package: OrderServiceApplication (main, Clock bean), StartupLogger (startup line) | starts the application; outside the four layers | — | — |

```mermaid
graph TD
  subgraph order-service
    API["api<br/>OrderController, HealthController, ApiExceptionHandler"]
    DOM["domain<br/>OrderService, OrderRules"]
    STO["store<br/>OrderStore, in memory"]
    CLI["client<br/>empty in cycle 01"]
  end
  API --> DOM
  DOM --> STO
  DOM -.-> CLI
```

## Build

- **Parent and runtime:** `spring-boot-starter-parent` 3.5.16, Java 21 (`java.version`), UTF-8 sources.
- **Dependencies:** `spring-boot-starter-web` (Spring MVC, Jackson, embedded Tomcat); `spring-boot-starter-actuator` (`/actuator/info`, `/actuator/health`); `spring-boot-starter-test` (test scope: JUnit 5, AssertJ, Mockito, Spring test support). No HTTP client library and no WireMock in cycle 01.
- **Build plugins:** `spring-boot-maven-plugin` (goal `build-info` writes the build information read by `/actuator/info`; the repackage goal makes `target/order-service-0.1.0.jar` runnable); `spotless-maven-plugin` 3.12.0 (google-java-format, `check` bound to the `verify` phase); `maven-surefire-plugin` with the JUnit 5 XML reporter and the display names of the tests as test case names (so the row ids of the tests appear in the XML); `versions-maven-plugin` 2.26.0 (used by the versioning command).
- **Product version:** the `VERSION` file and the `<version>` of pom.xml are both `0.1.0`.
- **Not present:** no coverage plugin (the Sonar plugin instance `01-sonar-local` is disabled), no container build, no deployment descriptor.

| Purpose | Command |
|---|---|
| build the jar without tests | `mvn -q -DskipTests package` |
| format the sources | `mvn -q spotless:apply` |
| unit tests | `mvn -q test -Dgroups=unit` |
| integration tests (also runs `spotless:check`) | `mvn -q verify -Dgroups=integration` |
| version sync | `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false` |

## Tests

- **Unit category:** `@Tag("unit")` on OrderRulesTest and OrderServiceTest (`src/test/java/org/example/tariffchange/order/domain/`).
- **Integration category:** `@Tag("integration")` on OrderApiTest, OrderWithoutPeersTest (`api/`) and ServiceStartupTest (the root test package of order).
- **Support code:** `src/test/java/org/example/tariffchange/order/support/FixedClockConfig.java` fixes the clock of the integration tests (`2026-12-08T13:00:00Z`). It is not a test class.
- **Report:** `target/surefire-reports/*.xml` (see the `## Test reporting` section of conventions.md).
- **Inventory:** the test items are in `docs-generated/test-inventory/`.

## Run

1. Build the jar: `mvn -q -DskipTests package`.
2. Start it: `java -jar target/order-service-0.1.0.jar`. The background start and the stop commands are in the environment coordinates below.
3. Check it: `GET http://localhost:8080/health` answers `OK`.
4. Debug (README): `java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:5005 -jar target/order-service-0.1.0.jar`.
5. Stop it: Ctrl-C in the terminal, or `kill <pid>` for a background process. Nothing needs cleaning up: the state is in memory.

## Configuration

### application.yml (verbatim from plan.md, [P-APP])

```yaml
server:
  port: 8080
spring:
  main:
    banner-mode: "off"
management:
  endpoints:
    web:
      exposure:
        include: health,info
logging:
  structured:
    format:
      console: logstash
```

### Configuration keys (verbatim from plan.md, "Configuration and build changes")

| Parameter | Where it comes from (default / file / env) | Local run | Unit/integration test | Container / compose | Dev deploy | If it is missing | Effect | Proving test |
|---|---|---|---|---|---|---|---|---|
| `server.port` | `src/main/resources/application.yml`, value `8080` | read from the jar's `application.yml` | the same `application.yml` from the main classpath, no test override; `ServiceStartupTest` starts the context with `webEnvironment = DEFINED_PORT`, so the configured port is the one called | — | — | the Spring Boot default, also `8080` | the TCP port the service listens on (`8080`) | `TC-26` |
| `management.endpoints.web.exposure.include` | `application.yml`, value `health,info` | read from `application.yml` | the same `application.yml` from the main classpath, no test override | — | — | only the Spring Boot default exposure (`health`): `/actuator/info` answers `404` | `info` in the list: `GET /actuator/info` answers `200` with `build.version` | `TC-26` |
| `logging.structured.format.console` | `application.yml`, value `logstash` | read from `application.yml` | the same `application.yml` from the main classpath, no test override; the console output is read with `OutputCaptureExtension` | — | — | plain-text console lines instead of JSON lines | `logstash`: one JSON line per log event on stdout, the startup line and the result lines included | `TC-27` |
| `spring.main.banner-mode` | `application.yml`, value `off` | read from `application.yml` | the same `application.yml` from the main classpath, no test override; the console output is read with `OutputCaptureExtension` | — | — | the Spring banner text is printed before the first JSON line | `off`: stdout holds only JSON lines | `TC-27` |

The environment variables of LLD section 3 (`ELIGIBILITY_SERVICE_URL`, `ELIGIBILITY_SERVICE_TIMEOUT_MS`, `PRICING_SERVICE_URL`, `PRICING_SERVICE_TIMEOUT_MS`) are not read in cycle 01. No secret is used.

## Technical contracts (verbatim from spec.md, DS23)

### Input rules (R-1, M1-R1)

| Field | Rule |
|---|---|
| `customerId` | required; `C-` followed by exactly 4 digits (for example `C-1001`) |
| `phoneNumber` | required; exactly 9 digits (for example `999000001`) |
| `targetTariff` | required; exactly one of `SMALL`, `MEDIUM`, `LARGE` |

M1 checks only the format of the tariff; whether the change is allowed is decided by M2 in a later cycle. The comparison is exact: no trimming of spaces and no case folding (`large` is wrong). Fields that are not listed are ignored.

### Order

| Field | Type | Content in this cycle |
|---|---|---|
| `orderId` | string | `ORD-` + a 4-digit counter, starting at `ORD-0001` |
| `customerId` | string | as given in the request |
| `phoneNumber` | string | as given in the request |
| `targetTariff` | string | as given in the request |
| `status` | string | always `ACCEPTED` (temporary, TMP-01) |
| `reasons` | array of strings | always `[]` |
| `price` | object or `null` | always `null` (no price in this cycle) |
| `createdAt` | string | the creation time, ISO-8601 in UTC (for example `2026-12-08T13:00:00Z`) |

Example of a saved order:

```json
{
  "orderId": "ORD-0001",
  "customerId": "C-1001",
  "phoneNumber": "999000001",
  "targetTariff": "LARGE",
  "status": "ACCEPTED",
  "reasons": [],
  "price": null,
  "createdAt": "2026-12-08T13:00:00Z"
}
```

The `price` field is present and `null`. Other values of `status` (`REJECTED`, `CANCELLED`) and the price object come in later cycles.

### POST /api/v1/orders

Request body:

```json
{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }
```

| Situation | Answer |
|---|---|
| Valid input, the line has no `ACCEPTED` order | `201` and the saved order (status `ACCEPTED`) |
| A field is missing, `null`, not a string, or has a wrong format; or the body is not a JSON object | `400`, code `VALIDATION_FAILED`; nothing is saved |
| The line already has an `ACCEPTED` order (R-3, M1-R2) | `409`, code `DUPLICATE_ORDER`; nothing is saved, the existing order is unchanged |

- The validation runs first, then the duplicate check: an invalid request for an existing line gets `400`.
- A line is identified by the pair `customerId` + `phoneNumber`.
- The order id counter advances only when an order is saved: a `400` or `409` answer does not use up an id.
- The request does not depend on any other service: with M2 and M3 not configured or not reachable, a valid order is saved and answered with `201`.

### GET /api/v1/orders/{orderId}

| Situation | Answer |
|---|---|
| The order exists | `200` and the order, the same content as returned at creation |
| No order has that id (including a malformed id) | `404`, code `ORDER_NOT_FOUND` |

### GET /api/v1/orders?customerId=

| Situation | Answer |
|---|---|
| `customerId` is a valid id (format as above) | `200` and an array of that customer's orders only, newest first; `[]` if the customer has none |
| `customerId` is missing or has a wrong format | `400`, code `VALIDATION_FAILED` |

"Newest first" is the reverse order of creation (the latest saved order first), which also holds when two orders carry the same `createdAt`. There is no paging: the whole list is returned.

### Error response

Every error answer is `application/problem+json` with the fields `status`, `code` and `detail` (HLD section 4). `detail` is a human-readable text; for `VALIDATION_FAILED` it names the offending field. The exact wording is not part of the contract; `status` and `code` are.

```json
{ "status": 400, "code": "VALIDATION_FAILED", "detail": "phoneNumber must be 9 digits" }
```

```json
{ "status": 409, "code": "DUPLICATE_ORDER", "detail": "The line already has an ACCEPTED order" }
```

```json
{ "status": 404, "code": "ORDER_NOT_FOUND", "detail": "Order ORD-0099 not found" }
```

### Error codes (as built, derived from src/ api/ApiExceptionHandler)

| Code | HTTP status | Raised by | Detail |
|---|---|---|---|
| VALIDATION_FAILED | 400 | ValidationException: the input rules, a body that is not a JSON object, a wrong customerId in the list query | the text of the failing field, for example `phoneNumber must be 9 digits` |
| DUPLICATE_ORDER | 409 | DuplicateOrderException | `The line already has an ACCEPTED order` |
| ORDER_NOT_FOUND | 404 | OrderNotFoundException | `Order <id> not found` |
| NOT_FOUND | 404 | framework: unknown path | `Not Found` |
| METHOD_NOT_ALLOWED | 405 | framework: unsupported method | `Method Not Allowed` |
| UNSUPPORTED_MEDIA_TYPE | 415 | framework: unsupported media type | `Unsupported Media Type` |
| INTERNAL_ERROR | 500 | any other exception | `Unexpected error` |

### Log lines (as built, from src/)

The console output is the Spring Boot structured log format `logstash`: one JSON object per line on stdout. The spec defines no log schema; this table is the as-built one.

| Line text | Level | Written by | When |
|---|---|---|---|
| `order-service started version=<VERSION> pricing=off` | INFO | StartupLogger | once, when the application is ready |
| `ORDER_ACCEPTED orderId=<id> customerId=<id>` | INFO | OrderService.create | after an order is saved |
| `ORDER_FOUND orderId=<id>` | INFO | OrderService.get | an order was found by its id |
| `ORDERS_LISTED customerId=<id> count=<n>` | INFO | OrderService.listByCustomer | a list was answered |
| `<CODE> <detail>` | INFO | ApiExceptionHandler | every refused request: VALIDATION_FAILED, DUPLICATE_ORDER, ORDER_NOT_FOUND, and the framework codes such as NOT_FOUND |
| `Unexpected error` with the stack trace | ERROR | ApiExceptionHandler | an unexpected failure, answered as INTERNAL_ERROR |

## Environment coordinates (verbatim from plan.md, KO1)

**Target environment:** local

### Components and endpoints

| Component | Repo path / image | Base URL | Port(s) | Health endpoint | Startup (verbatim command) | Shutdown / cleanup |
|---|---|---|---|---|---|---|
| `order-service` | repo root (`pom.xml`, `src/`), no image | `http://localhost:8080` | 8080 (HTTP); 5005 (debug, only when started with the `jdwp` option of the README) | `GET /health` → `200`, body `OK` | `mvn -q -DskipTests package && java -jar target/order-service-0.1.0.jar` | `Ctrl-C` in the terminal of the process; a background process: `kill <pid>`; nothing to clean up (state is in memory) |

### REST calls — copy-paste examples

| Call | Verb + endpoint | Headers | Request body | Expected response | Extracted value |
|---|---|---|---|---|---|
| health | `GET http://localhost:8080/health` | — | — | `200`, `OK` | — |
| build info | `GET http://localhost:8080/actuator/info` | — | — | `200`, `{"build":{"artifact":"order-service","name":"order-service","time":"2026-12-10T07:00:00.000Z","version":"0.1.0","group":"org.example.tariffchange"}}` (`version` equals `VERSION`) | `.build.version` |
| create order | `POST http://localhost:8080/api/v1/orders` | `Content-Type: application/json` | `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` | `201`, `{"orderId":"ORD-0001","customerId":"C-1001","phoneNumber":"999000001","targetTariff":"LARGE","status":"ACCEPTED","reasons":[],"price":null,"createdAt":"2026-12-08T13:00:00Z"}` | `.orderId` |
| create, invalid | `POST http://localhost:8080/api/v1/orders` | `Content-Type: application/json` | `{ "customerId": "C-1001", "phoneNumber": "12345", "targetTariff": "LARGE" }` | `400`, `application/problem+json`, `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"}` | — |
| create, duplicate | `POST http://localhost:8080/api/v1/orders` | `Content-Type: application/json` | the body of the first call, sent a second time | `409`, `application/problem+json`, `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"}` | — |
| get order | `GET http://localhost:8080/api/v1/orders/ORD-0001` | — | — | `200`, the order of the first call; an unknown id: `404`, `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0099 not found"}` | — |
| list orders | `GET http://localhost:8080/api/v1/orders?customerId=C-1001` | — | — | `200`, a JSON array of that customer's orders, newest first | — |

```bash
# health
curl -sS -i http://localhost:8080/health

# build info
curl -sS http://localhost:8080/actuator/info

# create an order
curl -sS -i -X POST 'http://localhost:8080/api/v1/orders' \
  -H 'Content-Type: application/json' \
  -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'

# get it back
curl -sS -i 'http://localhost:8080/api/v1/orders/ORD-0001'

# list the orders of the customer
curl -sS -i 'http://localhost:8080/api/v1/orders?customerId=C-1001'
```

The service has no authentication: no token is needed for any call.

### Test and API users

| User / client | Password / credential | Where it is valid | Role / scope / client-id | What we use it for |
|---|---|---|---|---|
| — | — | — | — | the service has no authentication and no user |

### Other parameters

| Parameter | Value | Where / when it is needed |
|---|---|---|
| Java / Maven | Java 21 (`java -version` → `21.0.3` on the development machine), Maven 3.9.11 | building and running |
| input values of the HLD built-in data | customer `C-1001`, lines `999000001` … `999000004` | ordinary input values in the calls above; M1 knows nothing about them in this cycle |
| build and unit test command | `mvn -q test -Dgroups=unit` | the unit category, report in `target/surefire-reports/*.xml` |
| integration test command | `mvn -q verify -Dgroups=integration` | the integration category, report in `target/surefire-reports/*.xml`; runs `spotless:check` too |
| format command | `mvn -q spotless:apply` | formats the Java sources before the build check |
| version of the product | `0.1.0` (`VERSION`, `pom.xml` `<version>`) | `build.version` of `/actuator/info`, `version=` of the startup line |

### Network and access prerequisites

None: the service runs on the developer machine and makes no outgoing call; the build needs access to Maven Central (the first build downloads the dependencies).

## Key decisions (as built)

- The request body is read raw and parsed by Jackson into a tree, not bound to a typed DTO, so `"customerId": 1001` is refused and not coerced into a string.
- The `store` package has its own flat record `StoredOrder` and imports nothing from `domain`, as the layer table requires.
- The test categories are selected by the JUnit 5 tags with `-Dgroups`; no extra test plugin is used.
- The Surefire XML carries the display names of the tests, so the row ids (`M1-1-01` …) resolve as evidence.

## Known limitations (accepted, as built)

- The store is in memory: every order is lost on restart; there is no persistence, paging, retry or authentication.
- The id format is `ORD-%04d`: from the 10000th order the id has five digits (`ORD-10000`). The spec does not define the behavior beyond `ORD-9999`.
- The duplicate check and the save are two synchronized calls: two identical requests arriving at the same moment may both be saved.
- TMP-01: every valid order is `ACCEPTED` without asking M2; the stand-in is removed in cycle 02 (see design-drift.md).
