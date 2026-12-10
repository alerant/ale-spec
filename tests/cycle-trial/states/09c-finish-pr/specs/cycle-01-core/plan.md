# Cycle 01: core — Plan

**Status:** `Done`
**Code-plan gate:** analyze-gate-check --plan-code-only — PASS, 0 Must fix (2026-12-10)
**Gate:** analyze-gate-check --plan-only — PASS, 0 Must fix (2026-12-10)
**The cycle builds the build system:** yes

## Goal and approach

The cycle builds the M1 order-service from an empty repository: a Spring Boot 3 web service on Java 21, built with Maven, that saves a tariff change order for a phone line, returns it by id, and lists a customer's orders newest first. The input is validated (M1-R1) and a second order for the same line is refused (M1-R2). No outgoing call exists: M2 and M3 are not called, so every valid order is saved as `ACCEPTED` without a price (the temporary structure TMP-01).

The code lives in the package `org.example.tariffchange.order` with four sub-packages that follow the `Architecture` table of `conventions.md`: `api`, `domain`, `store`, and `client` (empty in this cycle). Orders are kept in an in-memory map; the id counter lives in the same store.

The cycle builds the build system: the three `planned` rows of `conventions.md` (unit and integration test execution, versioning) become real commands, backed by the `pom.xml` of `[P-BUILD]`.

**The cycle does not affect deployment.** The project has no deployment target (`Deploy status` and `Trial deploy status` of `conventions.md` are `not-needed`): the service is built and run locally, so the plan has no `Deployment` subsection and no deployment descriptor. The environment variables of the LLD (`ELIGIBILITY_SERVICE_URL`, `ELIGIBILITY_SERVICE_TIMEOUT_MS`, `PRICING_SERVICE_URL`, `PRICING_SERVICE_TIMEOUT_MS`) are not read in this cycle; the startup line therefore always says `pricing=off`.

**Out of scope of this plan** (as in the spec):
- calling M2 and M3, the `REJECTED` status, reasons and the price object (cycle 02);
- the `503` and `422` answers, cancelling an order, reason codes;
- persistence, paging, retries, handling of simultaneous identical requests, authentication;
- the mock files for M2 and M3 and the end-to-end scenarios S1–S4 (cycle 02);
- the files of the cycle-1 Playwright API scenario (`e2e/`, DoD-10): a test artifact planned by the test plan, run after the merge by the pipeline outside the cycle.

### Architecture in the cycle

The service is one Spring Boot application with the layers of the `Architecture` table of `conventions.md`. Per layer, the cycle gets:

| Layer | What the cycle adds | May call (from `conventions.md`) |
|---|---|---|
| `api` | `OrderController` (three endpoints), `HealthController` (`GET /health`), `OrderResponse` and `ProblemBody` (the JSON shapes), `ApiExceptionHandler` (error answers) | domain |
| `domain` | `Order`, `OrderStatus`, `OrderRules` (M1-R1), `OrderService` (M1-R2, the create / get / list use cases), the three exceptions | store, client |
| `store` | `OrderStore` (the in-memory map and the id counter), `StoredOrder` | nothing |
| `client` | nothing: `package-info.java` only, the HTTP clients of M2 and M3 come in cycle 02 | nothing |

The application bootstrap (`OrderServiceApplication`, `StartupLogger`, `application.yml`) sits outside the four layers.

The main call chain follows the `May call` column: `OrderController` → `OrderService` → `OrderStore`; the `domain` layer never calls `api`, and `store` imports no `domain` type (the reason is in the decision table). The processing model is synchronous request-response: one HTTP request is handled on one thread, from the controller to the store and back, and every error is raised as a domain exception that `ApiExceptionHandler` turns into the `application/problem+json` answer — there is no queue, no async call and no retry.

The flow of the create call, as in the spec:

```mermaid
graph LR
  C["Client<br/>(M4 or direct call)"] -->|"① HTTP /api/v1/orders"| API["api<br/>REST endpoints"]
  API -->|"②"| D["domain<br/>validation, duplicate rule"]
  D -->|"③"| S["store<br/>orders in memory"]
```

```mermaid
sequenceDiagram
  participant C as Client
  participant M1 as M1 order-service
  C->>M1: ① POST /api/v1/orders (customerId, phoneNumber, targetTariff)
  M1->>M1: ② validate the three fields (M1-R1)
  alt a field is missing or has a wrong format
    M1-->>C: ③ 400 VALIDATION_FAILED
  else the line already has an ACCEPTED order (M1-R2)
    M1-->>C: ③ 409 DUPLICATE_ORDER
  else valid and new line
    M1->>M1: ④ assign the next id ORD-nnnn, save as ACCEPTED
    M1-->>C: ⑤ 201 the saved order
  end
```

## Affected components

All files are new (the repository holds no code yet):

- `pom.xml` — the build (`[P-BUILD]`)
- `src/main/resources/application.yml` — the configuration (`[P-APP]`)
- `src/main/java/org/example/tariffchange/order/OrderServiceApplication.java`, `StartupLogger.java` — the bootstrap (`[P-APP]`)
- `src/main/java/org/example/tariffchange/order/domain/` — `Order.java`, `OrderStatus.java`, `OrderRules.java`, `OrderService.java`, `ValidationException.java`, `DuplicateOrderException.java`, `OrderNotFoundException.java` (`[P-DOMAIN]`)
- `src/main/java/org/example/tariffchange/order/store/` — `OrderStore.java`, `StoredOrder.java` (`[P-STORE]`)
- `src/main/java/org/example/tariffchange/order/api/` — `OrderController.java`, `HealthController.java`, `OrderResponse.java`, `ProblemBody.java`, `ApiExceptionHandler.java` (`[P-API]`)
- `src/main/java/org/example/tariffchange/order/client/package-info.java` — the empty layer (`[P-APP]`)
- `README.md` — the first README of the new component (`[P-README]`)
- `conventions.md` — the gate configuration moves along (`[P-CONVENTIONS]`)

The documents of the project (`docs/test-LLD.md`, the mirror of the master copy) are not affected; `docs-generated/` is updated by `08-doc-sync`.

## Environment coordinates (KO1)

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

## Planned changes

### [P-BUILD] The Maven build, the formatting check and the version plumbing

- **Affected files:** `pom.xml` (new)
- **Layer:** —
- **Purpose and rationale:** the repository gets a Maven build that compiles the service on Java 21, runs the tests by their `@Tag` (`unit` or `integration`), checks the code format, packages a runnable jar and exposes the product version at runtime — because no build exists yet and the three `planned` commands of `conventions.md` cannot run without it. (Definition of done: supporting — every DoD item is proven by tests this build runs.)
- **Change details:**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>

  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.5.16</version>
    <relativePath/>
  </parent>

  <groupId>org.example.tariffchange</groupId>
  <artifactId>order-service</artifactId>
  <version>0.1.0</version>
  <name>order-service</name>

  <properties>
    <java.version>21</java.version>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-actuator</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-test</artifactId>
      <scope>test</scope>
    </dependency>
  </dependencies>

  <build>
    <plugins>
      <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
        <executions>
          <execution>
            <goals>
              <goal>build-info</goal>
            </goals>
          </execution>
        </executions>
      </plugin>
      <plugin>
        <groupId>com.diffplug.spotless</groupId>
        <artifactId>spotless-maven-plugin</artifactId>
        <version>3.12.0</version>
        <configuration>
          <java>
            <googleJavaFormat/>
          </java>
        </configuration>
        <executions>
          <execution>
            <phase>verify</phase>
            <goals>
              <goal>check</goal>
            </goals>
          </execution>
        </executions>
      </plugin>
      <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>versions-maven-plugin</artifactId>
        <version>2.26.0</version>
      </plugin>
    </plugins>
  </build>
</project>
```

  1. `spring-boot-starter-web` brings Spring MVC, Jackson and the embedded Tomcat; `spring-boot-starter-actuator` brings `/actuator/info`; `spring-boot-starter-test` brings JUnit 5, AssertJ, Mockito and the Spring test support (`@SpringBootTest`). No HTTP client library and no WireMock are added: nothing is called in this cycle.
  2. The `build-info` goal of `spring-boot-maven-plugin` writes `target/classes/META-INF/build-info.properties` in the `generate-resources` phase, which is what `/actuator/info` (`build.version`) and the `BuildProperties` bean read; the parent's `repackage` execution makes `target/order-service-0.1.0.jar` runnable in the `package` phase.
  3. The tests are selected by JUnit 5 tags through the Surefire property `groups`: every unit test class carries `@Tag("unit")` and every integration test class `@Tag("integration")`; without `-Dgroups` Surefire runs all of them. Surefire (`maven-surefire-plugin`, version managed by the parent) writes `target/surefire-reports/*.xml`, the artifact of the `## Test reporting` table.
  4. `spotless:check` runs in the `verify` phase (so `mvn -q verify -Dgroups=integration` enforces it); `mvn -q spotless:apply` rewrites the sources in the google-java-format style.
  5. The `{version}` of the versioning command replaces the `<version>` of `pom.xml`: `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false` (`versions-maven-plugin`, declared with a pinned version for a reproducible bump). The initial `<version>` is the content of `VERSION` (`0.1.0`).

**Build consumer inventory:**
- `mvn -q test -Dgroups=unit` — `maven-surefire-plugin` (managed by `spring-boot-starter-parent`) with JUnit 5 from `spring-boot-starter-test`
- `mvn -q verify -Dgroups=integration` — `maven-surefire-plugin` with `spring-boot-starter-test` (`@SpringBootTest`), `spring-boot-maven-plugin` (`repackage`, `build-info`) and `spotless-maven-plugin` (`check`) of the verify lifecycle
- `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false` — `versions-maven-plugin` `2.26.0`
- `mvn -q spotless:check` — `spotless-maven-plugin` `3.12.0` (`spotless:check` in the build, HLD section 7.1)
- the plugin instance `01-sonar-local` (`validate_scan`) — not in this cycle — the instance is disabled (`"enabled": false` in `.alespec-plugins/01-sonar-local/config.json`), so the build needs no coverage plugin
- the test framework of `conventions.md` (JUnit 5, AssertJ, `@SpringBootTest`) — `spring-boot-starter-test`
- WireMock (in-process, integration) — not in this cycle — M2 and M3 are not called until cycle 02
- the Playwright API tests (devint) — not in this cycle — they run after the merge, outside the cycle

### [P-APP] The application bootstrap, the configuration and the startup line

- **Affected files:** `src/main/java/org/example/tariffchange/order/OrderServiceApplication.java` (new), `src/main/java/org/example/tariffchange/order/StartupLogger.java` (new), `src/main/java/org/example/tariffchange/order/client/package-info.java` (new), `src/main/resources/application.yml` (new)
- **Layer:** —
- **Purpose and rationale:** the service starts on port 8080, exposes `GET /actuator/info` with the product version, writes one JSON line per event on stdout with the startup line `order-service started version=<VERSION> pricing=off`, and provides a controllable clock for `createdAt` — because the engineering rules of HLD section 7.1 require these, and a testable `createdAt` and the same-instant ordering of the list need a clock that a test can replace. (Definition of done: supporting — the engineering rules of HLD section 7.1 and DoD-01, DoD-08.)
- **Change details:**
  1. `OrderServiceApplication` — `@SpringBootApplication public class OrderServiceApplication` with `public static void main(String[] args)` that calls `SpringApplication.run(OrderServiceApplication.class, args)`, and one bean `@Bean public Clock clock()` returning `Clock.systemUTC()` (the source of `createdAt`; a test replaces it).
  2. `StartupLogger` — a `@Component` with `@EventListener(ApplicationReadyEvent.class) void logStarted()`; it reads `ObjectProvider<BuildProperties>`: `version = buildProperties.getVersion()` if the bean is there, `unknown` otherwise; it logs, through an SLF4J logger, exactly `order-service started version={} pricing=off` (`pricing` is fixed `off`: `PRICING_SERVICE_URL` is not read in this cycle).
  3. `client/package-info.java` — only the package declaration `package org.example.tariffchange.order.client;` with a one-line Javadoc: HTTP clients of M2 and M3, added in cycle 02.
  4. `application.yml` with this content:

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

### [P-DOMAIN] The order, the input rules and the order use cases

- **Affected files:** `src/main/java/org/example/tariffchange/order/domain/Order.java`, `OrderStatus.java`, `OrderRules.java`, `OrderService.java`, `ValidationException.java`, `DuplicateOrderException.java`, `OrderNotFoundException.java` (all new)
- **Layer:** `domain`
- **Purpose and rationale:** the business rules live in one place: a valid request becomes an `ACCEPTED` order with the next id and a UTC creation time, an invalid request is refused before anything is saved, a second order for a line that has an `ACCEPTED` order is refused, and get and list return what was saved — because without this layer the three endpoints have no rules to apply and the validation order (format first, then duplicate) would be scattered over the controller. (Definition of done: DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09)
- **Change details:**
  1. `OrderStatus` — `public enum OrderStatus { ACCEPTED }` (`REJECTED` and `CANCELLED` come in later cycles).
  2. `Order` — `public record Order(String orderId, String customerId, String phoneNumber, String targetTariff, OrderStatus status, List<String> reasons, Instant createdAt)`; `reasons` is always the empty list in this cycle.
  3. `ValidationException`, `DuplicateOrderException`, `OrderNotFoundException` — unchecked (`extends RuntimeException`), each with a one-argument constructor taking the `detail` text; `getMessage()` is the `detail`.
  4. `OrderRules` — `public final class OrderRules` with three static methods, each takes the raw JSON value (`Object`) and returns the validated `String` or throws `ValidationException`:
     - `static String customerId(Object value)` — rule: required, `C-` followed by exactly 4 digits (regex `C-[0-9]{4}`, matched against the whole string); `detail`: `customerId is required` (value missing or `null`), `customerId must be a string` (not a JSON string), `customerId must be C- followed by 4 digits` (wrong format);
     - `static String phoneNumber(Object value)` — rule: required, exactly 9 digits (`[0-9]{9}`); `detail`: `phoneNumber is required`, `phoneNumber must be a string`, `phoneNumber must be 9 digits`;
     - `static String targetTariff(Object value)` — rule: required, exactly one of `SMALL`, `MEDIUM`, `LARGE`; `detail`: `targetTariff is required`, `targetTariff must be a string`, `targetTariff must be one of SMALL, MEDIUM, LARGE`.

     The comparison is exact: no trimming of spaces and no case folding (`large` and ` LARGE` are wrong). The input rules of the spec:

     | Field | Rule |
     |---|---|
     | `customerId` | required; `C-` followed by exactly 4 digits (for example `C-1001`) |
     | `phoneNumber` | required; exactly 9 digits (for example `999000001`) |
     | `targetTariff` | required; exactly one of `SMALL`, `MEDIUM`, `LARGE` |

     M1 checks only the format of the tariff; whether the change is allowed is decided by M2 in a later cycle. Fields that are not listed are ignored.
  5. `OrderService` — `@Service public class OrderService` with the constructor `OrderService(OrderStore store, Clock clock)` and three public methods:
     - `Order create(Map<String, Object> body)` — in this order: validates `customerId`, then `phoneNumber`, then `targetTariff` with `OrderRules` (the first failure throws `ValidationException`, so an invalid request for an existing line gets `400`); then the duplicate rule M1-R2: if `store.existsByLineAndStatus(customerId, phoneNumber, "ACCEPTED")` is true, throws `DuplicateOrderException("The line already has an ACCEPTED order")`; otherwise saves with `store.save(customerId, phoneNumber, targetTariff, "ACCEPTED", List.of(), Instant.now(clock).truncatedTo(ChronoUnit.SECONDS))`, maps the `StoredOrder` to an `Order` and logs `ORDER_ACCEPTED orderId={} customerId={}`. A line is the pair `customerId` + `phoneNumber`. The status is always `ACCEPTED` and no other service is asked: this is the temporary structure TMP-01, marked in the code with a one-line comment `TMP-01: M2 is not asked yet (cycle 02)`; no switch exists.
     - `Order get(String orderId)` — `store.findById(orderId)`; absent → `OrderNotFoundException("Order " + orderId + " not found")` (also for a malformed id); present → logs `ORDER_FOUND orderId={}`.
     - `List<Order> listByCustomer(String customerId)` — validates `customerId` with `OrderRules.customerId` (`null` → `customerId is required`), returns `store.findByCustomerNewestFirst(customerId)` mapped to `Order` (an empty list for a customer without orders) and logs `ORDERS_LISTED customerId={} count={}`.
  6. The status text of the store is mapped with `OrderStatus.valueOf(stored.status())`; the order id counter is not touched here: it advances only inside `store.save`, so a `400` or `409` answer does not use up an id.

### [P-STORE] The in-memory order store and the id counter

- **Affected files:** `src/main/java/org/example/tariffchange/order/store/OrderStore.java`, `StoredOrder.java` (both new)
- **Layer:** `store`
- **Purpose and rationale:** orders are kept in an in-memory map in saving order, with ids `ORD-0001`, `ORD-0002`, … handed out only for saved orders, so that the duplicate rule, get by id and the newest-first list have one source of truth — because the service has no database and the list order (reverse of saving) must hold even for orders with the same `createdAt`. (Definition of done: DoD-03, DoD-06, DoD-08)
- **Change details:**
  1. `StoredOrder` — `public record StoredOrder(String orderId, String customerId, String phoneNumber, String targetTariff, String status, List<String> reasons, Instant createdAt)`; the status is a plain text, so that `store` imports no `domain` type.
  2. `OrderStore` — `@Component public class OrderStore` with a `LinkedHashMap<String, StoredOrder>` (insertion order = saving order) and an `int` counter that starts at `1`; every public method is `synchronized`:
     - `StoredOrder save(String customerId, String phoneNumber, String targetTariff, String status, List<String> reasons, Instant createdAt)` — builds the id with `String.format("ORD-%04d", counter)`, increments the counter, stores and returns the order;
     - `Optional<StoredOrder> findById(String orderId)`;
     - `List<StoredOrder> findByCustomerNewestFirst(String customerId)` — the orders of the customer in the reverse order of saving (not sorted by `createdAt`, so equal timestamps keep the rule);
     - `boolean existsByLineAndStatus(String customerId, String phoneNumber, String status)`.
  3. The behavior beyond `ORD-9999` is not defined (accepted POC limitation of the spec).

### [P-API] The REST endpoints, the JSON shapes and the error answers

- **Affected files:** `src/main/java/org/example/tariffchange/order/api/OrderController.java`, `HealthController.java`, `OrderResponse.java`, `ProblemBody.java`, `ApiExceptionHandler.java` (all new)
- **Layer:** `api`
- **Purpose and rationale:** clients can create, get and list orders over HTTP with exactly the answers of the spec — `201` with the order, `400` `VALIDATION_FAILED`, `409` `DUPLICATE_ORDER`, `404` `ORDER_NOT_FOUND`, `200` lists — and every error is an `application/problem+json` body with `status`, `code` and `detail`; `GET /health` answers without calling anything — because without the controller the domain rules are not reachable, and a typed request DTO would silently turn `"customerId": 1001` into a valid string. (Definition of done: DoD-01, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09, DoD-10)
- **Change details:**
  1. `OrderResponse` — `public record OrderResponse(String orderId, String customerId, String phoneNumber, String targetTariff, String status, List<String> reasons, Object price, String createdAt)` with `static OrderResponse from(Order order)`: `status` is `order.status().name()`, `price` is always `null` (the `price` field is present and `null` in this cycle), `createdAt` is `DateTimeFormatter.ISO_INSTANT.format(order.createdAt())`. Jackson writes the fields in this order and writes `null` values (the Spring Boot default). The example of a saved order:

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

  2. `ProblemBody` — `public record ProblemBody(int status, String code, String detail)`; the three error answers of the spec:

```json
{ "status": 400, "code": "VALIDATION_FAILED", "detail": "phoneNumber must be 9 digits" }
```

```json
{ "status": 409, "code": "DUPLICATE_ORDER", "detail": "The line already has an ACCEPTED order" }
```

```json
{ "status": 404, "code": "ORDER_NOT_FOUND", "detail": "Order ORD-0099 not found" }
```

  3. `OrderController` — `@RestController @RequestMapping("/api/v1/orders")`, constructor `OrderController(OrderService orderService, ObjectMapper objectMapper)`:
     - `@PostMapping ResponseEntity<OrderResponse> create(@RequestBody(required = false) String body)` — the raw body is parsed with `objectMapper.readTree(body)` (any content type is accepted, no coercion of numbers to strings); a missing or blank body, text that is not JSON (`JsonProcessingException`), and a JSON value that is not an object (`[]`, `null`, a string, a number) throw `ValidationException("request body must be a JSON object")`; an object is converted with `objectMapper.convertValue(node, new TypeReference<Map<String, Object>>() {})` and passed to `orderService.create`; the answer is `ResponseEntity.status(201).body(OrderResponse.from(order))`.
     - `@GetMapping("/{orderId}") OrderResponse get(@PathVariable String orderId)` → `orderService.get(orderId)`.
     - `@GetMapping List<OrderResponse> list(@RequestParam(name = "customerId", required = false) String customerId)` → `orderService.listByCustomer(customerId)` mapped with `OrderResponse::from`; a missing parameter reaches the domain as `null` and is refused there.
  4. `ApiExceptionHandler` — `@RestControllerAdvice`; every handler returns `ResponseEntity<ProblemBody>` with `Content-Type: application/problem+json` and logs one result line `<code> <detail>` at `INFO`: `ValidationException` → `400`, code `VALIDATION_FAILED`; `DuplicateOrderException` → `409`, code `DUPLICATE_ORDER`; `OrderNotFoundException` → `404`, code `ORDER_NOT_FOUND`; the `detail` is the exception message. A catch-all handler (`Exception`) covers the rest (FT-10, drift-01): a framework `ErrorResponse` keeps its status, its `code` is the status name in upper case with underscores (`NOT_FOUND`, `METHOD_NOT_ALLOWED`, `UNSUPPORTED_MEDIA_TYPE`) and its `detail` is the standard reason phrase of the status, never the raw parser text; any other exception is `500`, code `INTERNAL_ERROR`, `detail` `Unexpected error`, and the cause is logged.
  5. `HealthController` — `@RestController`, `@GetMapping(value = "/health", produces = "text/plain") String health()` returns `OK` with status `200`; it calls no other class and no other module.
  6. The answers of the endpoints, as in the spec:

     `POST /api/v1/orders`, request body `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }`:

     | Situation | Answer |
     |---|---|
     | Valid input, the line has no `ACCEPTED` order | `201` and the saved order (status `ACCEPTED`) |
     | A field is missing, `null`, not a string, or has a wrong format; or the body is not a JSON object | `400`, code `VALIDATION_FAILED`; nothing is saved |
     | The line already has an `ACCEPTED` order (R-3, M1-R2) | `409`, code `DUPLICATE_ORDER`; nothing is saved, the existing order is unchanged |

     `GET /api/v1/orders/{orderId}`:

     | Situation | Answer |
     |---|---|
     | The order exists | `200` and the order, the same content as returned at creation |
     | No order has that id (including a malformed id) | `404`, code `ORDER_NOT_FOUND` |

     `GET /api/v1/orders?customerId=`:

     | Situation | Answer |
     |---|---|
     | `customerId` is a valid id (format as above) | `200` and an array of that customer's orders only, newest first; `[]` if the customer has none |
     | `customerId` is missing or has a wrong format | `400`, code `VALIDATION_FAILED` |

     The validation runs first, then the duplicate check; the request does not depend on any other service; there is no paging; "newest first" is the reverse order of saving.

### [P-README] The README of the new component

- **Affected files:** `README.md` (new, repository root)
- **Layer:** —
- **Purpose and rationale:** a developer finds in one file how to build, start, debug and read the logs of the service — because the service is a new component and its first README is part of building it. (Definition of done: supporting — the README of a new component.)
- **Change details:** the sections: what the service does (saves, gets and lists tariff change orders, in memory); the build `mvn -q -DskipTests package`; the start `java -jar target/order-service-0.1.0.jar`; the port `8080`; the debug start `java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:5005 -jar target/order-service-0.1.0.jar`; the logs (JSON lines on stdout, the startup line `order-service started version=<VERSION> pricing=off`, the result lines `ORDER_ACCEPTED`, `ORDER_FOUND`, `ORDERS_LISTED`, `VALIDATION_FAILED`, `DUPLICATE_ORDER`, `ORDER_NOT_FOUND`); the test commands `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration`; the connections (none in this cycle: M2 and M3 are not called).

### [P-CONVENTIONS] The gate configuration moves with the build

- **Affected files:** `conventions.md` (sections `## Test execution`, `## Versioning`, `## Ports and services`)
- **Layer:** —
- **Purpose and rationale:** the rows that wait for the build get the real commands and the port of the service is recorded — because `run-tests.py`, the validation and the version bump read these sections, and a `planned —` row stops them. (Definition of done: supporting — the build system of the cycle, `[P-BUILD]`.)
- **Change details:**
  1. `## Test execution`, `### Project-level run table`: the `Command` cell of the `unit` row `planned — mvn -q test -Dgroups=unit` becomes `mvn -q test -Dgroups=unit`; that of the `integration` row `planned — mvn -q verify -Dgroups=integration` becomes `mvn -q verify -Dgroups=integration`; the other cells stay.
  2. `## Versioning`: the single row `| — | — | planned — mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false |` becomes `| order-service | — | mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false |`.
  3. `## Ports and services`: the empty row of the table becomes `| order-service | 8080 |`.
  4. The `## Test reporting` table already names `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration` with the artifact `target/surefire-reports/*.xml`; it stays unchanged, the Surefire plugin of `[P-BUILD]` writes that path.

### [P-TEST-SUITE] The unit and integration test classes and the fixed clock

- **Affected files:** `src/test/java/org/example/tariffchange/order/domain/OrderRulesTest.java` (new), `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java` (new), `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` (new), `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java` (new), `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java` (new), `src/test/java/org/example/tariffchange/order/support/FixedClockConfig.java` (new)
- **Layer:** —
- **Purpose and rationale:** the test rows `M1-1-01 … M1-1-06` of the LLD (and the id sequence case `M1-1-01b`) become automated unit and integration tests, and the four configuration keys of `application.yml` get a proving test — because without these files no `DoD-NN` has evidence in the validation, and the same-instant ordering of the list needs a clock that a test fixes. (Definition of done: DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09)
- **Change details:**
  1. The five `*Test.java` classes carry the content of the data sheets in `[P-TEST-UNIT]` and `[P-TEST-INT]`: `OrderRulesTest` (TC-01 … TC-06) and `OrderServiceTest` (TC-07 … TC-16) are `@Tag("unit")`; `OrderApiTest` (TC-17 … TC-24, TC-28), `OrderWithoutPeersTest` (TC-25) and `ServiceStartupTest` (TC-26, TC-27) are `@Tag("integration")`. Every test has `@DisplayName` starting with its row id.
  2. `FixedClockConfig` — the shared test configuration that fixes the time source of the integration tests, so that `createdAt` is `2026-12-08T13:00:00Z` for every order and all orders of a test are saved within the same clock instant:

```java
package org.example.tariffchange.order.support;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;

@TestConfiguration(proxyBeanMethods = false)
public class FixedClockConfig {

  public static final Instant NOW = Instant.parse("2026-12-08T13:00:00Z");

  @Bean
  @Primary
  Clock fixedClock() {
    return Clock.fixed(NOW, ZoneOffset.UTC);
  }
}
```

  3. The bean method is named `fixedClock` (not `clock`): the production bean `clock` of `OrderServiceApplication` stays, and `@Primary` makes the fixed one win without a bean-definition override. The unit tests build the clock themselves with `Clock.fixed(Instant.parse("2026-12-08T13:00:00Z"), ZoneOffset.UTC)` and need no Spring context.
  4. All six files are formatted by `mvn -q spotless:apply` before the build, because `spotless:check` of the `verify` phase covers `src/test/java` too.

## New dependencies

Maven dependencies (versions managed by `spring-boot-starter-parent` `3.5.16`):
- `org.springframework.boot:spring-boot-starter-web`
- `org.springframework.boot:spring-boot-starter-actuator`
- `org.springframework.boot:spring-boot-starter-test` (test scope: JUnit 5, AssertJ, Mockito, Spring test)

Maven build plugins:
- `org.springframework.boot:spring-boot-maven-plugin` (version managed by the parent; goals `repackage`, `build-info`)
- `com.diffplug.spotless:spotless-maven-plugin` `3.12.0` (goal `check`)
- `org.codehaus.mojo:versions-maven-plugin` `2.26.0` (goal `set`, run by the versioning command)

## Configuration and build changes

The environment variables of LLD section 3 are not read in this cycle. The cycle adds the application keys of `application.yml`; the service has no container and no deployment, so those two run modes read `—`.

| Parameter | Where it comes from (default / file / env) | Local run | Unit/integration test | Container / compose | Dev deploy | If it is missing | Effect | Proving test |
|---|---|---|---|---|---|---|---|---|
| `server.port` | `src/main/resources/application.yml`, value `8080` | read from the jar's `application.yml` | the same `application.yml` from the main classpath, no test override; `ServiceStartupTest` starts the context with `webEnvironment = DEFINED_PORT`, so the configured port is the one called | — | — | the Spring Boot default, also `8080` | the TCP port the service listens on (`8080`) | `TC-26` |
| `management.endpoints.web.exposure.include` | `application.yml`, value `health,info` | read from `application.yml` | the same `application.yml` from the main classpath, no test override | — | — | only the Spring Boot default exposure (`health`): `/actuator/info` answers `404` | `info` in the list: `GET /actuator/info` answers `200` with `build.version` | `TC-26` |
| `logging.structured.format.console` | `application.yml`, value `logstash` | read from `application.yml` | the same `application.yml` from the main classpath, no test override; the console output is read with `OutputCaptureExtension` | — | — | plain-text console lines instead of JSON lines | `logstash`: one JSON line per log event on stdout, the startup line and the result lines included | `TC-27` |
| `spring.main.banner-mode` | `application.yml`, value `off` | read from `application.yml` | the same `application.yml` from the main classpath, no test override; the console output is read with `OutputCaptureExtension` | — | — | the Spring banner text is printed before the first JSON line | `off`: stdout holds only JSON lines | `TC-27` |

## Schema artifacts

| Artifact | Type | File | Status |
|---|---|---|---|
| — | none: the contract is the JSON of `[P-API]`, no OpenAPI descriptor, Redis key map or database schema is introduced | — | `Reviewed` |

## Reverse coverage — the scope gate (SC1)

| Plan capability / section | Spec source (a requirement or `DoD-NN`) |
|---|---|
| `[P-BUILD]` Maven build, formatting check, version plumbing | supporting — the build system of the cycle (the design input) that runs the tests proving DoD-01 … DoD-09 |
| `[P-APP]` bootstrap, configuration, startup line, clock | supporting — the engineering rules of HLD section 7.1 (health, build info, JSON log lines, startup line) and the clock for DoD-01 and DoD-08 |
| `[P-DOMAIN]` order, input rules, use cases | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09 |
| `[P-STORE]` in-memory store and id counter | DoD-03, DoD-06, DoD-08 |
| `[P-API]` endpoints, JSON shapes, error answers | DoD-01, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09, DoD-10 |
| `[P-README]` README of the new component | supporting — the first README of a new component |
| `[P-CONVENTIONS]` real commands and port in `conventions.md` | supporting — the build system of the cycle (`[P-BUILD]`) |
| `[P-TEST-SUITE]` unit and integration test classes, fixed clock | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09 |
| `[P-TEST-UNIT]` the unit tests of the input rules and the order use cases | DoD-01, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09 |
| `[P-TEST-INT]` the integration tests of the API, of the independence from M2 and M3, and of the startup | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09 |

## Testing strategy

The test levels follow LLD section 7 and the decision `Q02`:

- **Unit** (JUnit 5, AssertJ, `@Tag("unit")`): the input rules of M1-R1 (`OrderRules`) and the order use cases with the duplicate rule M1-R2 (`OrderService` on a real, in-memory `OrderStore` and a fixed `Clock`). No Spring context, no mock: the store is a plain in-memory map, so nothing external has to be replaced.
- **Integration** (`@SpringBootTest`, `@Tag("integration")`): the whole application in one JVM — controller, service, store, error handler — called through `MockMvc`; one class starts the real server on port `8080` to prove the configuration keys. The fixed clock of `FixedClockConfig` replaces the system clock. M2 and M3 are not called in this cycle, so there is no peer to stub; the proof that nothing is called uses an in-process JDK `HttpServer` with a request counter (Q03 item 4; WireMock comes with cycle 02).
- **E2E:** not planned. The Playwright API scenario on devint (`DoD-10`) is `[outside the cycle: the post-merge pipeline runs the end-to-end tests against the deployed service]`, and the trial has no environment to run it on (`Q02`).
- **Manual:** the seven `TS-NN` scenarios below are the executable form of the spec cases for a person with `curl` and the locally started jar; the automated evidence of every `DoD-NN` is the `TC-NN` tests listed in `Spec coverage`.

Rules that hold for every test of the cycle:

- the test name starts with its row id: `@DisplayName("M1-1-03 second order for the same line returns 409")`; the row ids are `M1-1-01`, `M1-1-01b`, `M1-1-02`, `M1-1-03`, `M1-1-04`, `M1-1-05`, `M1-1-06`;
- every test class carries `@Tag("unit")` or `@Tag("integration")`, because the project commands select by `-Dgroups`;
- every case starts with an empty store: the unit tests create a new `OrderStore` per test, the integration tests use `@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)`, so the first saved order of a test is `ORD-0001`;
- a mock or stub is used only for a call that leaves the service; no such call exists in this cycle.

**Temporary structure TMP-01 (`compatibility version`):** every valid order is saved as `ACCEPTED` and M2 is not asked until cycle 02. The stand-in behavior is proven by `DoD-01` (`TC-07`, `TC-17`, `TS-01`) and its independence from M2 and M3 by `DoD-02` (`TC-25`, `TS-01` steps 7 and 8).

**Recurring expectations (TC1):** `specs/test-conventions.md` holds no item yet (its only line says that nothing is provided), so no recipe or baseline item is lifted over. **Test inventory:** `docs-generated/test-inventory/` does not exist yet, so no existing test can be reused and every test below is new; `08-doc-sync` creates the inventory at the end of the cycle.

**Target environment:** local; no scenario calls a remote component, so no `[remote]` scenario and no non-local category exist (`REMOTE-N/A: the cycle runs on the developer machine only`).

## Designing test scenarios — dimensions and observation points (TD1–TD7)

The dimensions of the cycle (the six dimensions of the design recipe, with the relevant values only):

| # | Dimension | Relevant values in this cycle |
|---|---|---|
| 1 | instance count and concurrency | one instance, one request at a time; simultaneous identical requests are an accepted limitation of the spec and are not tested |
| 2 | initial state | empty store (`TS-01`, `TS-02`, `TS-03`, `TS-06`); a line that already has an `ACCEPTED` order (`TS-04`); several customers and lines saved (`TS-07`) |
| 3 | lifecycle band or state | one status only: `ACCEPTED` (`REJECTED` and `CANCELLED` come in later cycles) |
| 4 | resource scope | the line is the pair `customerId` + `phoneNumber`: same pair, same customer with another phone, another customer with the same phone (`TS-04`); the list is scoped to one customer (`TS-07`) |
| 5 | input class | valid; missing; `null`; wrong JSON type; wrong format; not a JSON object (`TS-03`); unknown, malformed and existing ids (`TS-06`); valid, missing and malformed `customerId` of the list (`TS-07`) |
| 6 | order and timing | validation before the duplicate rule (`TS-04` step 7); several orders in the same clock instant (`TC-23`, best effort in `TS-07` step 11); a refused request does not use up an id (`TS-02`) |

**Product:** one scenario per behavior of the spec — create (`TS-01`), id sequence (`TS-02`), input refusal with 20 input classes as the steps of one scenario (`TS-03`), duplicate rule over 3 scopes plus the validation order (`TS-04`), get (`TS-05`), unknown id (`TS-06`), list with 4 query classes (`TS-07`) = 7 scenarios. No two combinations that exercise different code paths are merged: the 20 input classes of `TS-03` all reach the same validation path in `OrderRules` and differ only in the field, so they are steps, not scenarios. The empty and invalid list queries stay in `TS-07` because they use the same endpoint and the same saved orders.

**Observation quartet:** every scenario reads the direct response (status, `Content-Type`, fields); the counted side effect is the number of saved orders (`jq length` of the customer's list) or the next free id; the directly read state is the order read back by id or the list (the store has no other reading interface); the negative control is the absence of an effect — nothing saved after a `400` or `409`, no id used up, no other customer's order in the list. The cycle has no timing expectation (no "does not block" claim), so no measured threshold is needed.

**Countability (TD3):** "nothing is saved" and "exactly one order" are counted with the list of the customer (`jq length`) and the id sequence; "no outgoing call to M2 or M3" is counted by the request counter of the in-process listener in `TC-25`; the manual `TS-01` shows the same result as an unchanged answer and an unchanged log.

## Test scenarios

All scenarios run against the locally started jar (`E2E infrastructure`, steps 1–3) and start with an empty store: the service is stopped and started again before each scenario. The address of the service is `http://localhost:8080`; there is no authentication, so no header besides `Content-Type: application/json` is needed. `jq` is used only to count and to pick fields.

#### TS-01 [local] — M1-1-01 a valid order is created and needs no other service  (DoD-01, DoD-02)

**What we test:** a valid request is answered `201` with the complete order in status `ACCEPTED` (`ORD-0001`, input values unchanged, `reasons` `[]`, `price` `null`, `createdAt` in ISO-8601 UTC), and the answer is the same when M2 and M3 are neither configured nor reachable — exactly one order is saved and nothing outgoing is attempted (DoD-01, DoD-02).
**Prerequisite:** the service freshly started with an empty store and without `ELIGIBILITY_SERVICE_URL` and `PRICING_SERVICE_URL` (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | confirm that M2 and M3 are not configured | `printenv ELIGIBILITY_SERVICE_URL PRICING_SERVICE_URL; echo "exit=$?"` | nothing printed except `exit=1` |
| 2 | read the state before (negative baseline) | `curl -sS -i 'http://localhost:8080/api/v1/orders?customerId=C-1001'` | `200`, body `[]` |
| 3 | create the order | `curl -sS -i -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `201`, header `Content-Type: application/json`, body `{"orderId":"ORD-0001","customerId":"C-1001","phoneNumber":"999000001","targetTariff":"LARGE","status":"ACCEPTED","reasons":[],"price":null,"createdAt":"…"}` with `createdAt` as a UTC instant |
| 4 | read state: the stored order without the time | `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 \| jq -c 'del(.createdAt)'` | `{"orderId":"ORD-0001","customerId":"C-1001","phoneNumber":"999000001","targetTariff":"LARGE","status":"ACCEPTED","reasons":[],"price":null}` |
| 5 | read state: the time format | `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 \| jq -r .createdAt \| grep -cE '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$'` | `1` |
| 6 | counted side effect: exactly one order saved, one result line | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq length; grep -c 'ORDER_ACCEPTED' service.log` | `1` and `1` on two lines |
| 7 | restart with M2 and M3 configured at an address where nothing listens | `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; (ELIGIBILITY_SERVICE_URL=http://localhost:9 PRICING_SERVICE_URL=http://localhost:9 java -jar target/order-service-0.1.0.jar > service.log 2>&1 & echo $! > .service.pid); until curl -fsS http://localhost:8080/health; do sleep 1; done` | the last command prints `OK` |
| 8 | the same request with unreachable peers (negative control: no outgoing attempt) | `curl -sS -o /dev/null -w '%{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'; grep -ciE 'ConnectException\|Connection refused' service.log` | `201` and `0` on two lines — the order was saved without any connection attempt |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### step 2 — the state before
GET {{base}}/api/v1/orders?customerId=C-1001

### step 3 — create the order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 4 and 5 — read it back
GET {{base}}/api/v1/orders/ORD-0001

### step 6 — count the orders of the customer
GET {{base}}/api/v1/orders?customerId=C-1001

### step 8 — the same request, after the restart with unreachable peers
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }
```

#### TS-02 [local] — M1-1-01b ids are consecutive and only saved orders use them  (DoD-03)

**What we test:** ids run `ORD-0001`, `ORD-0002`, `ORD-0003` in the order of saving, and a `400` answer and a `409` answer in between do not use up an id (DoD-03).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | the first order | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' \| jq -r .orderId` | `ORD-0001` |
| 2 | an order for another line | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000004", "targetTariff": "SMALL" }' \| jq -r .orderId` | `ORD-0002` |
| 3 | an invalid request (wrong phone number) | `curl -sS -i -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "12345", "targetTariff": "LARGE" }'` | `400`, body `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"}` |
| 4 | a duplicate of the first line | `curl -sS -i -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `409`, body `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"}` |
| 5 | the third order | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000003", "targetTariff": "MEDIUM" }' \| jq -r .orderId` | `ORD-0003` — steps 3 and 4 did not use up an id |
| 6 | counted side effect and read state: three orders, newest first | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq -r '.[].orderId'` | three lines: `ORD-0003`, `ORD-0002`, `ORD-0001` |
| 7 | negative control: no fourth id exists | `curl -sS -i http://localhost:8080/api/v1/orders/ORD-0004` | `404`, body `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0004 not found"}` |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### step 1 — the first order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 2 — an order for another line
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000004", "targetTariff": "SMALL" }

### step 3 — an invalid request
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "12345", "targetTariff": "LARGE" }

### step 4 — a duplicate of the first line
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 5 — the third order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000003", "targetTariff": "MEDIUM" }

### step 6 — the list, newest first
GET {{base}}/api/v1/orders?customerId=C-1001

### step 7 — no fourth id exists
GET {{base}}/api/v1/orders/ORD-0004
```

#### TS-03 [local] — M1-1-02 a missing or wrong field is refused and nothing is saved  (DoD-04)

**What we test:** each of the 20 invalid inputs is answered `400` with code `VALIDATION_FAILED` and a `detail` that names the offending field, and no refused request saves an order or uses up an id — the next valid order is still `ORD-0001` (DoD-04).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | `customerId` missing | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId is required"} 400` |
| 2 | `phoneNumber` missing | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber is required"} 400` |
| 3 | `targetTariff` missing | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff is required"} 400` |
| 4 | `customerId` is `null` | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": null, "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId is required"} 400` |
| 5 | `customerId` is a number | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": 1001, "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be a string"} 400` |
| 6 | `customerId` lower-case prefix | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "c-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 7 | `customerId` wrong prefix | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "X-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 8 | `customerId` too few digits | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-100", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 9 | `customerId` too many digits | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-10012", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 10 | `customerId` has a non-digit | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-10A1", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 11 | `phoneNumber` too short | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "99900000", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"} 400` |
| 12 | `phoneNumber` too long | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "9990000011", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"} 400` |
| 13 | `phoneNumber` has a non-digit | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "99900000A", "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be 9 digits"} 400` |
| 14 | `phoneNumber` is a number | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": 999000001, "targetTariff": "LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"phoneNumber must be a string"} 400` |
| 15 | `targetTariff` not a tariff | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff must be one of SMALL, MEDIUM, LARGE"} 400` |
| 16 | `targetTariff` wrong case | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "large" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff must be one of SMALL, MEDIUM, LARGE"} 400` |
| 17 | `targetTariff` with a space | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": " LARGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff must be one of SMALL, MEDIUM, LARGE"} 400` |
| 18 | empty JSON object | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{}'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId is required"} 400` |
| 19 | body is a JSON array | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '[]'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"request body must be a JSON object"} 400` |
| 20 | body is not JSON | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d 'this is not json'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"request body must be a JSON object"} 400` |
| 21 | negative control: nothing was saved | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001'` | `200`, body `[]` |
| 22 | negative control: no id was used up | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' \| jq -r .orderId` | `ORD-0001` |
| 23 | the media type of an error | `curl -sS -o /dev/null -w '%{content_type}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{}'` | `application/problem+json` |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### step 1 — customerId missing
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 2 — phoneNumber missing
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "targetTariff": "LARGE" }

### step 3 — targetTariff missing
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001" }

### step 4 — customerId is null
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": null, "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 5 — customerId is a number
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": 1001, "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 6 — customerId lower-case prefix
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "c-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 7 — customerId wrong prefix
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "X-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 8 — customerId too few digits
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-100", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 9 — customerId too many digits
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-10012", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 10 — customerId has a non-digit
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-10A1", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 11 — phoneNumber too short
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "99900000", "targetTariff": "LARGE" }

### step 12 — phoneNumber too long
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "9990000011", "targetTariff": "LARGE" }

### step 13 — phoneNumber has a non-digit
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "99900000A", "targetTariff": "LARGE" }

### step 14 — phoneNumber is a number
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": 999000001, "targetTariff": "LARGE" }

### step 15 — targetTariff not a tariff
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }

### step 16 — targetTariff wrong case
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "large" }

### step 17 — targetTariff with a space
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": " LARGE" }

### step 18 and 23 — empty JSON object
POST {{base}}/api/v1/orders
Content-Type: application/json

{}

### step 19 — body is a JSON array
POST {{base}}/api/v1/orders
Content-Type: application/json

[]

### step 20 — body is not JSON
POST {{base}}/api/v1/orders
Content-Type: application/json

this is not json

### step 21 — nothing was saved
GET {{base}}/api/v1/orders?customerId=C-1001

### step 22 — the next valid order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }
```

#### TS-04 [local] — M1-1-03 a second order for the same line is refused  (DoD-05)

**What we test:** an order for a line (customer + phone number) that already has an `ACCEPTED` order is answered `409` `DUPLICATE_ORDER` whatever the tariff, nothing changes, another phone or another customer is not a duplicate, and an invalid request for the existing line is `400` and not `409` (DoD-05).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | the first order of the line | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' \| jq -r .orderId` | `ORD-0001` |
| 2 | the same order again | `curl -sS -i -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `409`, header `Content-Type: application/problem+json`, body `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"}` |
| 3 | the same line with another tariff | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "SMALL" }'` | `{"status":409,"code":"DUPLICATE_ORDER","detail":"The line already has an ACCEPTED order"} 409` |
| 4 | read state: the original order is unchanged | `curl -sS http://localhost:8080/api/v1/orders/ORD-0001 \| jq -c '[.orderId,.targetTariff,.status]'` | `["ORD-0001","LARGE","ACCEPTED"]` |
| 5 | counted side effect: still one order | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq length` | `1` |
| 6 | negative control: another phone of the same customer is not a duplicate | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "LARGE" }' -o /dev/null` | `201` |
| 7 | negative control: another customer with the same phone is not a duplicate | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1002", "phoneNumber": "999000001", "targetTariff": "LARGE" }' -o /dev/null` | `201` |
| 8 | validation comes before the duplicate rule | `curl -sS -w ' %{http_code}\n' -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"targetTariff must be one of SMALL, MEDIUM, LARGE"} 400` |
| 9 | counted side effect: the customer `C-1001` has two orders | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq length` | `2` |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### steps 1, 2 — the order and its repetition
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 3 — the same line with another tariff
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "SMALL" }

### step 4 — the original order
GET {{base}}/api/v1/orders/ORD-0001

### steps 5 and 9 — the orders of the customer
GET {{base}}/api/v1/orders?customerId=C-1001

### step 6 — another phone
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "LARGE" }

### step 7 — another customer, same phone
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1002", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 8 — an invalid request for the existing line
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }
```

#### TS-05 [local] — M1-1-04 get by id returns the order as created  (DoD-06)

**What we test:** the order read by its id is byte-for-byte the body that the creation returned, `createdAt` included (DoD-06).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | create and keep the body | `curl -sS -w '%{http_code}\n' -o created.json -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }'` | `201`, the file `created.json` holds the order with `orderId` `ORD-0001` |
| 2 | read it by id | `curl -sS -w '%{http_code}\n' -o fetched.json http://localhost:8080/api/v1/orders/ORD-0001` | `200` |
| 3 | the two bodies are equal | `cmp created.json fetched.json && echo same` | `same` |
| 4 | read state: the identifying fields | `jq -c '[.orderId,.customerId,.phoneNumber,.targetTariff,.status]' fetched.json` | `["ORD-0001","C-1001","999000001","LARGE","ACCEPTED"]` |
| 5 | negative control: reading does not change the state | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq length` | `1` |

**Cleanup:** `rm -f created.json fetched.json`; stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### step 1 — create the order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 2 — read it by id
GET {{base}}/api/v1/orders/ORD-0001

### step 5 — the orders of the customer
GET {{base}}/api/v1/orders?customerId=C-1001
```

#### TS-06 [local] — M1-1-05 an unknown or malformed id is answered 404  (DoD-07)

**What we test:** an id that no order has — on an empty store, next to an existing order, and a malformed one — is answered `404` `ORDER_NOT_FOUND` as `application/problem+json`, and nothing else is returned (DoD-07).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | an id on an empty store | `curl -sS -i http://localhost:8080/api/v1/orders/ORD-0001` | `404`, header `Content-Type: application/problem+json`, body `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0001 not found"}` |
| 2 | create the first order | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' \| jq -r .orderId` | `ORD-0001` |
| 3 | another id next to an existing order | `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders/ORD-0002` | `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order ORD-0002 not found"} 404` |
| 4 | a malformed id | `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders/abc` | `{"status":404,"code":"ORDER_NOT_FOUND","detail":"Order abc not found"} 404` |
| 5 | negative control: the existing order is still found | `curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:8080/api/v1/orders/ORD-0001` | `200` |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### step 1 — an id on an empty store
GET {{base}}/api/v1/orders/ORD-0001

### step 2 — create the first order
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 3 — another id
GET {{base}}/api/v1/orders/ORD-0002

### step 4 — a malformed id
GET {{base}}/api/v1/orders/abc
```

#### TS-07 [local] — M1-1-06 the list holds only the customer's orders, newest first  (DoD-08, DoD-09)

**What we test:** the list of a customer holds exactly that customer's orders in reverse order of creation, a customer without orders gets `[]`, and a missing or malformed `customerId` is `400` `VALIDATION_FAILED` (DoD-08, DoD-09).
**Prerequisite:** the service freshly started with an empty store (`E2E infrastructure`, steps 1–3).

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | order for `C-1001` / `999000001` | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }' \| jq -r .orderId` | `ORD-0001` |
| 2 | order for `C-1002` / `999000005` | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1002", "phoneNumber": "999000005", "targetTariff": "SMALL" }' \| jq -r .orderId` | `ORD-0002` |
| 3 | order for `C-1001` / `999000004` | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000004", "targetTariff": "SMALL" }' \| jq -r .orderId` | `ORD-0003` |
| 4 | order for `C-1001` / `999000002` | `curl -sS -X POST http://localhost:8080/api/v1/orders -H 'Content-Type: application/json' -d '{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "MEDIUM" }' \| jq -r .orderId` | `ORD-0004` |
| 5 | the list of `C-1001`, newest first | `curl -sS -w '\n%{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| tail -n 1; curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq -r '.[].orderId'` | `200`, then three lines: `ORD-0004`, `ORD-0003`, `ORD-0001` |
| 6 | negative control: the other customer's order is not in the list | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq '[.[].customerId] \| unique'` | `["C-1001"]` |
| 7 | the list of `C-1002` | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1002' \| jq -r '.[].orderId'` | one line: `ORD-0002` |
| 8 | a customer without orders | `curl -sS -w ' %{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=C-3333'` | `[] 200` |
| 9 | no `customerId` | `curl -sS -w ' %{http_code}\n' http://localhost:8080/api/v1/orders` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId is required"} 400` |
| 10 | wrong format of `customerId` | `curl -sS -w ' %{http_code}\n' 'http://localhost:8080/api/v1/orders?customerId=1001'` | `{"status":400,"code":"VALIDATION_FAILED","detail":"customerId must be C- followed by 4 digits"} 400` |
| 11 | orders of the same second keep the order (best effort by hand; `TC-23` proves it with a fixed clock) | `curl -sS 'http://localhost:8080/api/v1/orders?customerId=C-1001' \| jq -r '[.[].createdAt] \| length'` | `3` — the three `C-1001` orders, the same newest-first sequence as in step 5 even when their `createdAt` values are equal |

**Cleanup:** stop the service and remove its files (`E2E infrastructure`, step 4).

```http
@base = http://localhost:8080

### steps 1 and 3 and 4 — orders of C-1001 (body of step 1)
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }

### step 2 — order of C-1002
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1002", "phoneNumber": "999000005", "targetTariff": "SMALL" }

### step 3 — second line of C-1001
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000004", "targetTariff": "SMALL" }

### step 4 — third line of C-1001
POST {{base}}/api/v1/orders
Content-Type: application/json

{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "MEDIUM" }

### steps 5, 6, 11 — the list of C-1001
GET {{base}}/api/v1/orders?customerId=C-1001

### step 7 — the list of C-1002
GET {{base}}/api/v1/orders?customerId=C-1002

### step 8 — a customer without orders
GET {{base}}/api/v1/orders?customerId=C-3333

### step 9 — no customerId
GET {{base}}/api/v1/orders

### step 10 — wrong format
GET {{base}}/api/v1/orders?customerId=1001
```

## Machine-readable run table (run-tests.py)

| Category | Type | Prerequisite | Command | Result file | Format | Cleanup | Environment | Phase | Preparation | Working directory |
|---|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `mvn -q test -Dgroups=unit` | `target/surefire-reports/*.xml` | junit | — | local | implement, validate | `rm -rf target/surefire-reports` | — |
| integration | gyors | — | `mvn -q verify -Dgroups=integration` | `target/surefire-reports/*.xml` | junit | — | local | implement, validate | `rm -rf target/surefire-reports` | — |

The two categories are the two categories of `conventions.md`. No `e2e`, `dev-test`, `package-smoke` or `sandbox` row exists: the project has no E2E level (`Q02`), no deployment target and no trial deploy (the cycle does not affect deployment). Both categories write into the same Surefire folder, so the Preparation cell removes it before each run and the counts of the two categories do not mix. The integration command also runs `spotless:check` of the `verify` phase, so unformatted test code fails that category.

## E2E infrastructure

The strategy is the closed question `Q02` (no E2E level; unit and integration in one JVM) and the technical defaults of `Q03`. The sections below hold the environment preparation of the automated tests and of the seven manual scenarios.

- **Level:** no browser E2E and no API E2E on a deployed instance; the tests run in-process.
- **Running services:** no container and no stack. The service under test is started inside the test JVM (`@SpringBootTest`), or, for the manual scenarios, as the packaged jar on the developer machine. No database, no broker and no identity provider exist in this cycle.
- **Mocking justification:** M2 (eligibility) and M3 (pricing) are not called in this cycle, so nothing is mocked; the only stand-in is the in-process JDK `HttpServer` of `TC-25`, which counts incoming requests to prove that none arrive.
- **Authentication:** none; the API has no authentication in cycle 1 and no test user exists.
- **Seed data:** none; every test and scenario starts with an empty store.
- **Network access:** Maven Central for the build; no VPN, proxy or cluster login.
- **Port:** `8080` must be free for the manual scenarios and for `ServiceStartupTest`.
- **Frontend and backend tools:** no frontend; the backend tools are JUnit 5 with AssertJ, Spring Boot Test with `MockMvc` and `TestRestTemplate`, and Surefire.

Manual start and stop of the service (steps 1–4 are the preparation referenced by `TS-01` … `TS-07`):

1. Build the jar: `mvn -q -DskipTests package`
2. Start the service in the background: `(java -jar target/order-service-0.1.0.jar > service.log 2>&1 & echo $! > .service.pid)`
3. Wait for the service: `until curl -fsS http://localhost:8080/health; do sleep 1; done` — the poll ends when the answer is `OK`.
4. Stop and clean up: `kill "$(cat .service.pid)"; while kill -0 "$(cat .service.pid)" 2>/dev/null; do sleep 1; done; rm -f .service.pid service.log`

The order of the preparation of the automated runs: `mvn -q spotless:apply`, then the unit command, then the integration command (the integration category builds the application inside the test JVM and needs no jar).

## Regression impact

There is no regression impact: the cycle builds the first feature of a new component, no existing test file or E2E script exists in the repository, and `docs-generated/test-inventory/` does not exist yet. From cycle 02 on, the tests of this cycle are the regression base of the create, get and list behavior.

## Test specification

The approach: unit tests prove the input rules and the order use cases without a Spring context, on a real in-memory store and a fixed clock; integration tests prove the same behavior through HTTP in one JVM, the independence from M2 and M3, and the configuration keys of `application.yml`; nothing is mocked because the service calls nothing. Every test name starts with its row id (`M1-1-01` … `M1-1-06`, `M1-1-01b`).

### Spec coverage

| Spec source | Plan test case(s) | Level |
|---|---|---|
| M1-1-01 — a valid order is created | `TS-01`, `TC-07`, `TC-17`, `TC-25` | unit, integration |
| M1-1-01b — ids are consecutive and only saved orders use them | `TS-02`, `TC-08`, `TC-18` | unit, integration |
| M1-1-02 — a missing or wrong field is refused | `TS-03`, `TC-01`, `TC-02`, `TC-03`, `TC-04`, `TC-05`, `TC-06`, `TC-09`, `TC-19` | unit, integration |
| M1-1-03 — a second order for the same line is refused | `TS-04`, `TC-10`, `TC-11`, `TC-12`, `TC-20` | unit, integration |
| M1-1-04 — get by id returns the order | `TS-05`, `TC-13`, `TC-21` | unit, integration |
| M1-1-05 — an unknown id is answered 404 | `TS-06`, `TC-14`, `TC-22` | unit, integration |
| M1-1-06 — the list holds only the customer's orders, newest first | `TS-07`, `TC-15`, `TC-16`, `TC-23`, `TC-24` | unit, integration |
| End-to-end scenario of cycle 1 (create / get / list) | not planned (`Q02`): the three calls are covered in-process by `TC-17`, `TC-21` and `TC-23`, and by `TS-01`, `TS-05` and `TS-07` by hand | integration |
| DoD-01 | `TS-01`, `TC-07`, `TC-17` | unit, integration |
| DoD-02 | `TS-01`, `TC-25` | integration |
| DoD-03 | `TS-02`, `TC-08`, `TC-18` | unit, integration |
| DoD-04 | `TS-03`, `TC-01`, `TC-03`, `TC-05`, `TC-09`, `TC-19` | unit, integration |
| DoD-05 | `TS-04`, `TC-10`, `TC-11`, `TC-12`, `TC-20` | unit, integration |
| DoD-06 | `TS-05`, `TC-13`, `TC-21` | unit, integration |
| DoD-07 | `TS-06`, `TC-14`, `TC-22` | unit, integration |
| DoD-08 | `TS-07`, `TC-15`, `TC-23` | unit, integration |
| DoD-09 | `TS-07`, `TC-16`, `TC-24` | unit, integration |
| FT-10 — framework errors use the problem format | `TC-28` | integration |
| DoD-10 — end-to-end scenario on the deployed service | cannot be tested in this cycle: `[outside the cycle: the post-merge pipeline runs the end-to-end tests against the deployed service]`; no E2E test is planned here (`Q02`) | — |
| configuration keys `server.port`, `management.endpoints.web.exposure.include`, `logging.structured.format.console`, `spring.main.banner-mode` | cannot be a manual scenario of its own: the keys are supporting configuration without a spec case, proven by the automated `TC-26` and `TC-27`; by hand the `GET /health` poll in step 3 of the `E2E infrastructure` shows the port | integration |

### Lifecycle

| Level | When we write it | When we run it | What it blocks |
|---|---|---|---|
| Unit | BEFORE the implementation (RED), `OrderRulesTest` and `OrderServiceTest` | every commit, `mvn -q test -Dgroups=unit` | the RED→GREEN cycle of the domain and store tasks |
| Integration | AFTER the domain code, BEFORE the API code (RED), then green with it | `mvn -q verify -Dgroups=integration` | closing the cycle |
| E2E | not planned (`Q02`) | — | — |

### [P-TEST-UNIT] Unit tests

#### `src/test/java/org/example/tariffchange/order/domain/OrderRulesTest.java` (new)

**What it verifies:** the input rules of M1-R1 on the raw JSON values: a missing, `null`, non-string or badly formatted `customerId`, `phoneNumber` or `targetTariff` throws `ValidationException` with the exact `detail`, and a correct value is returned unchanged, with an exact comparison (no trimming, no case folding) (DoD-04).
**How to run:** JUnit 5 + AssertJ — `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest -Dsurefire.failIfNoSpecifiedTests=false`
**Fixtures and test data:** `—` (the values are `@ValueSource` / `@CsvSource` arguments in the class; `@Tag("unit")` on the class)
**Test cases:** `M1-1-02 customerId that is missing, null, not a string or badly formatted is refused` (`m1_1_02_customerIdRefused`) → `TC-01`, step 4 to 10 of `TS-03` · `M1-1-02 customerId C-1001 is accepted` (`m1_1_02_customerIdAccepted`) → `TC-02` · `M1-1-02 phoneNumber that is missing, not a string, too short, too long or with a non-digit is refused` (`m1_1_02_phoneNumberRefused`) → `TC-03`, steps 2, 11 to 14 of `TS-03` · `M1-1-02 phoneNumber 999000001 is accepted` (`m1_1_02_phoneNumberAccepted`) → `TC-04` · `M1-1-02 targetTariff that is missing, not a string, unknown, in a wrong case or with a space is refused` (`m1_1_02_targetTariffRefused`) → `TC-05`, steps 3, 15 to 17 of `TS-03` · `M1-1-02 targetTariff SMALL, MEDIUM and LARGE are accepted` (`m1_1_02_targetTariffAccepted`) → `TC-06`
**Prerequisite:** no external prerequisite

| TC-ID | What it verifies | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-01 | `OrderRules.customerId` refuses every wrong value with the matching `detail` and never returns it (DoD-04) | parameterized, one row per input | `null`; `1001` (an `Integer`); `"c-1001"`; `"X-1001"`; `"C-100"`; `"C-10012"`; `"C-10A1"` | `ValidationException`; message `customerId is required` for `null`, `customerId must be a string` for `1001`, `customerId must be C- followed by 4 digits` for the five strings |
| TC-02 | a correct `customerId` is returned unchanged (DoD-04, negative control of TC-01) | one call | `"C-1001"` | returns `"C-1001"` |
| TC-03 | `OrderRules.phoneNumber` refuses every wrong value with the matching `detail` (DoD-04) | parameterized | `null`; `999000001` (an `Integer`); `"99900000"`; `"9990000011"`; `"99900000A"` | `ValidationException`; messages `phoneNumber is required`, `phoneNumber must be a string`, then `phoneNumber must be 9 digits` three times |
| TC-04 | a correct `phoneNumber` is returned unchanged (DoD-04) | one call | `"999000001"` | returns `"999000001"` |
| TC-05 | `OrderRules.targetTariff` refuses unknown, wrongly cased and space-padded values, and a missing or non-string one (DoD-04) | parameterized | `null`; `7` (an `Integer`); `"HUGE"`; `"large"`; `" LARGE"` | `ValidationException`; messages `targetTariff is required`, `targetTariff must be a string`, then `targetTariff must be one of SMALL, MEDIUM, LARGE` three times |
| TC-06 | the three tariffs are accepted (DoD-04) | parameterized | `"SMALL"`, `"MEDIUM"`, `"LARGE"` | returns the same string |

#### `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java` (new)

**What it verifies:** the order use cases on a real in-memory `OrderStore` and a fixed clock: a valid order is saved as `ACCEPTED` with consecutive ids, a refused request saves nothing and uses no id, the duplicate rule works per line and comes after the validation, get finds or refuses an id, and the list is scoped to the customer and newest first (DoD-01, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09).
**How to run:** JUnit 5 + AssertJ — `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest -Dsurefire.failIfNoSpecifiedTests=false`
**Fixtures and test data:** `—` (a new `OrderStore` and `Clock.fixed(Instant.parse("2026-12-08T13:00:00Z"), ZoneOffset.UTC)` are built in `@BeforeEach`; the lines of the HLD data `C-1001` with `999000001` … `999000004` are the input; `@Tag("unit")` on the class)
**Test cases:** `M1-1-01 a valid order is saved as ACCEPTED with the id ORD-0001` (`m1_1_01_validOrderSaved`) → `TC-07`, step 3 of `TS-01` · `M1-1-01b ids are consecutive and refused requests do not use them` (`m1_1_01b_idsConsecutive`) → `TC-08`, `TS-02` · `M1-1-02 a refused request saves nothing` (`m1_1_02_refusedSavesNothing`) → `TC-09`, steps 21 and 22 of `TS-03` · `M1-1-03 a second order for the same line is refused` (`m1_1_03_duplicateRefused`) → `TC-10`, steps 2 to 5 of `TS-04` · `M1-1-03 the line is customer and phone number together` (`m1_1_03_lineIsCustomerAndPhone`) → `TC-11`, steps 6 and 7 of `TS-04` · `M1-1-03 validation comes before the duplicate rule` (`m1_1_03_validationBeforeDuplicate`) → `TC-12`, step 8 of `TS-04` · `M1-1-04 get returns the order as created` (`m1_1_04_getReturnsOrder`) → `TC-13`, `TS-05` · `M1-1-05 an unknown or malformed id is not found` (`m1_1_05_unknownIdNotFound`) → `TC-14`, `TS-06` · `M1-1-06 the list is newest first and only for the customer, also within the same instant` (`m1_1_06_listNewestFirst`) → `TC-15`, steps 5 to 7 of `TS-07` · `M1-1-06 the list is empty for a customer without orders and refuses a missing or malformed customerId` (`m1_1_06_listEmptyAndInvalid`) → `TC-16`, steps 8 to 10 of `TS-07`
**Prerequisite:** no external prerequisite

| TC-ID | What it verifies | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-07 | a valid request is saved as `ACCEPTED` with the first id, the input unchanged, no reasons and the clock time (DoD-01) | `create` on an empty store | `{"customerId":"C-1001","phoneNumber":"999000001","targetTariff":"LARGE"}` | `Order` with `orderId` `ORD-0001`, `customerId` `C-1001`, `phoneNumber` `999000001`, `targetTariff` `LARGE`, `status` `ACCEPTED`, `reasons` `[]`, `createdAt` `2026-12-08T13:00:00Z` |
| TC-08 | ids follow the order of saving and a `ValidationException` or `DuplicateOrderException` between two saves does not use up an id (DoD-03) | create `C-1001`/`999000001`, create `C-1001`/`999000004`, create with `phoneNumber` `12345`, repeat `C-1001`/`999000001`, create `C-1001`/`999000003` | the five requests of M1-1-01b | ids `ORD-0001`, `ORD-0002`, a `ValidationException`, a `DuplicateOrderException`, `ORD-0003` |
| TC-09 | a refused request leaves the store empty and the next valid order is `ORD-0001` (DoD-04) | `create` with `{}`, then `listByCustomer("C-1001")`, then a valid `create` | `{}`, then `C-1001`/`999000001`/`LARGE` | `ValidationException` with `customerId is required`; list `[]`; the valid order has `orderId` `ORD-0001` |
| TC-10 | a second request for the line is refused with `The line already has an ACCEPTED order`, whatever the tariff, and the first order is unchanged (DoD-05) | create `C-1001`/`999000001`/`LARGE`, then the same, then with `SMALL` | the three requests | `DuplicateOrderException` twice; `get("ORD-0001")` still has `targetTariff` `LARGE`; `listByCustomer("C-1001")` has size `1` |
| TC-11 | the line is the pair customer and phone number (DoD-05) | create `C-1001`/`999000001`, then `C-1001`/`999000002`, then `C-1002`/`999000001` | the three requests | all three saved: `ORD-0001`, `ORD-0002`, `ORD-0003` |
| TC-12 | an invalid request for an existing line is a `ValidationException`, not a `DuplicateOrderException` (DoD-05) | create `C-1001`/`999000001`/`LARGE`, then `C-1001`/`999000001`/`HUGE` | the two requests | the second throws `ValidationException` with `targetTariff must be one of SMALL, MEDIUM, LARGE` |
| TC-13 | `get` returns the order equal to the one `create` returned, `createdAt` included (DoD-06) | create, then `get("ORD-0001")` | `C-1001`/`999000001`/`LARGE` | the two `Order` records are equal |
| TC-14 | `get` of an unknown or malformed id throws `OrderNotFoundException` with `Order <id> not found` (DoD-07) | `get` on an empty store, after one order, and with a malformed id | `ORD-0001`; `ORD-0002`; `abc` | `OrderNotFoundException`; messages `Order ORD-0001 not found`, `Order ORD-0002 not found`, `Order abc not found` |
| TC-15 | the list holds only the customer's orders, newest first, and keeps the rule for orders with the same `createdAt` (DoD-08) | the four creates of M1-1-06 under the fixed clock (all `createdAt` equal), then `listByCustomer("C-1001")` and `listByCustomer("C-1002")` | `C-1001`/`999000001`, `C-1002`/`999000005`, `C-1001`/`999000004`, `C-1001`/`999000002` | `C-1001`: `ORD-0004`, `ORD-0003`, `ORD-0001`; `C-1002`: `ORD-0002` only |
| TC-16 | the list is empty for a valid customer without orders and refuses a missing or malformed `customerId` (DoD-09) | `listByCustomer` three times | `"C-3333"`; `null`; `"1001"` | `[]`; `ValidationException` `customerId is required`; `ValidationException` `customerId must be C- followed by 4 digits` |

### [P-TEST-INT] Integration tests

#### `src/test/java/org/example/tariffchange/order/api/OrderApiTest.java` (new)

**What it verifies:** the HTTP contract of the three order endpoints end to end in one JVM — status, `Content-Type`, body and error code of every case of M1-1-01 … M1-1-06 — and that a refused request leaves the state unchanged (DoD-01, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08, DoD-09).
**How to run:** `@SpringBootTest` + `MockMvc` — `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest -Dsurefire.failIfNoSpecifiedTests=false`
**Fixtures and test data:** `src/test/java/org/example/tariffchange/order/support/FixedClockConfig.java` (a new file — in the `[P-TEST-SUITE]` entry of the `Planned changes`, with its code); `@SpringBootTest`, `@AutoConfigureMockMvc`, `@Import(FixedClockConfig.class)`, `@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)` and `@Tag("integration")` on the class
**Test cases:** `M1-1-01 a valid order is answered 201 with the complete order` (`m1_1_01_createReturns201`) → `TC-17`, `TS-01` · `M1-1-01b ids are consecutive over HTTP` (`m1_1_01b_idsConsecutive`) → `TC-18`, `TS-02` · `M1-1-02 every invalid input is answered 400 VALIDATION_FAILED and nothing is saved` (`m1_1_02_invalidInputsRefused`) → `TC-19`, `TS-03` · `M1-1-03 a second order for the same line is answered 409 DUPLICATE_ORDER` (`m1_1_03_duplicateIs409`) → `TC-20`, `TS-04` · `M1-1-04 get by id returns the order as created` (`m1_1_04_getById`) → `TC-21`, `TS-05` · `M1-1-05 an unknown or malformed id is answered 404 ORDER_NOT_FOUND` (`m1_1_05_unknownIdIs404`) → `TC-22`, `TS-06` · `M1-1-06 the list is newest first and only for the customer` (`m1_1_06_listNewestFirst`) → `TC-23`, steps 5 to 7 of `TS-07` · `M1-1-06 an empty or invalid list query` (`m1_1_06_listEmptyAndInvalid`) → `TC-24`, steps 8 to 10 of `TS-07` · `errors outside the domain are answered in the problem format with a code` (`frameworkErrorsUseProblemFormat`) → `TC-28` (drift-01)
**Prerequisite:** no external prerequisite

| TC-ID | What it verifies | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-17 | the creation answer is `201` with the full order and the clock time (DoD-01) | `POST` on an empty store | `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` | `201`, `application/json`, `orderId` `ORD-0001`, `status` `ACCEPTED`, `reasons` `[]`, `price` `null`, `createdAt` `2026-12-08T13:00:00Z` |
| TC-18 | ids are consecutive over HTTP and a `400` and a `409` do not use up an id (DoD-03) | five `POST` calls of M1-1-01b | see the steps below | `ORD-0001`, `ORD-0002`, `400`, `409`, `ORD-0003` |
| TC-19 | each of the 20 invalid inputs is `400` `VALIDATION_FAILED` and nothing is saved (DoD-04) | 20 `POST` calls, then `GET` of the list, then a valid `POST` | the 20 bodies of `TS-03` | every call `400`, `application/problem+json`, the `detail` of the step; list `[]`; the valid order `ORD-0001` |
| TC-20 | the duplicate rule over HTTP: `409` for the same line, `201` for another phone or customer, `400` before `409` (DoD-05) | seven calls of M1-1-03 | see the steps below | `201`, `409`, `409`, unchanged order and list size `1`, `201`, `201`, `400` |
| TC-21 | get by id returns the body of the creation (DoD-06) | `POST`, then `GET /api/v1/orders/ORD-0001` | `C-1001`/`999000001`/`LARGE` | `200`, content equal to the creation response |
| TC-22 | an unknown or malformed id is `404` `ORDER_NOT_FOUND` as `application/problem+json` (DoD-07) | three `GET` calls | `ORD-0001` on an empty store; `ORD-0002` next to an order; `abc` | `404`, `code` `ORDER_NOT_FOUND`, `detail` `Order <id> not found` |
| TC-23 | the list is scoped to the customer and newest first with equal `createdAt` (DoD-08) | four `POST` calls, two `GET` calls | the four orders of M1-1-06 | `C-1001`: `ORD-0004`, `ORD-0003`, `ORD-0001`; `C-1002`: `ORD-0002` |
| TC-24 | an empty list and a refused `customerId` of the list (DoD-09) | three `GET` calls | `customerId=C-3333`; no parameter; `customerId=1001` | `200` `[]`; `400` `customerId is required`; `400` `customerId must be C- followed by 4 digits` |
| TC-28 | an error of the framework is a problem answer with a generic code (FT-10, drift-01) | `DELETE` of an order, `GET` of an unknown path, and a controller call that throws an unexpected exception | `DELETE /api/v1/orders/ORD-0001`; `GET /no-such-path`; an unexpected `RuntimeException` | `405` `METHOD_NOT_ALLOWED`; `404` `NOT_FOUND`; `500` `INTERNAL_ERROR` with `detail` `Unexpected error`; all `application/problem+json` with `$.status`, `$.code`, `$.detail` |

**What it verifies (TC-17):** the creation answer is `201` `application/json` with the full order of M1-1-01 (DoD-01).

1. **Create the order** — `POST /api/v1/orders` through `MockMvc`
   - Headers: `Content-Type: application/json`
   - Body: `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }`
   - Expected: `201`, `Content-Type` `application/json`; `$.orderId` `ORD-0001`, `$.customerId` `C-1001`, `$.phoneNumber` `999000001`, `$.targetTariff` `LARGE`, `$.status` `ACCEPTED`, `$.reasons` empty array, `$.price` `null`, `$.createdAt` `2026-12-08T13:00:00Z`.

**What it verifies (TC-18):** ids are consecutive over HTTP and refused requests do not use them (DoD-03).

1. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`, `$.orderId` `ORD-0001`.
2. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000004", "targetTariff": "SMALL" }` → `201`, `$.orderId` `ORD-0002`.
3. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "12345", "targetTariff": "LARGE" }` → `400`.
4. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `409`.
5. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000003", "targetTariff": "MEDIUM" }` → `201`, `$.orderId` `ORD-0003`.

**What it verifies (TC-19):** each of the 20 invalid inputs of M1-1-02 is answered `400` `application/problem+json` with `$.status` `400`, `$.code` `VALIDATION_FAILED` and the expected `$.detail`, and nothing is saved (DoD-04). The test is one method with a table of the 20 inputs of `TS-03` steps 1 to 20 and `assertAll`, because `@DirtiesContext` makes one method per input expensive.

1. For each of the 20 bodies of `TS-03` (steps 1 to 20) — `POST /api/v1/orders`
   - Headers: `Content-Type: application/json`
   - Body: the body of the step (for example `{ "customerId": "C-100", "phoneNumber": "999000001", "targetTariff": "LARGE" }`; the last two are the text `[]` and the text `this is not json`)
   - Expected: `400`, `Content-Type` `application/problem+json`, `$.status` `400`, `$.code` `VALIDATION_FAILED`, `$.detail` as in the expected result of the step (for example `customerId must be C- followed by 4 digits`).
2. `GET /api/v1/orders?customerId=C-1001` → `200`, body `[]`.
3. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`, `$.orderId` `ORD-0001`.

**What it verifies (TC-20):** the duplicate rule over HTTP (DoD-05).

1. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`, `$.orderId` `ORD-0001`.
2. The same request again → `409`, `Content-Type` `application/problem+json`, `$.code` `DUPLICATE_ORDER`, `$.detail` `The line already has an ACCEPTED order`.
3. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "SMALL" }` → `409`, `$.code` `DUPLICATE_ORDER`.
4. `GET /api/v1/orders/ORD-0001` → `200`, `$.targetTariff` `LARGE`; `GET /api/v1/orders?customerId=C-1001` → `200`, array of size `1`.
5. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "LARGE" }` → `201`.
6. `POST /api/v1/orders` `{ "customerId": "C-1002", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`.
7. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "HUGE" }` → `400`, `$.code` `VALIDATION_FAILED`.

**What it verifies (TC-21):** get by id returns the same JSON as the creation (DoD-06).

1. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`; the response content is kept.
2. `GET /api/v1/orders/ORD-0001` → `200`, `Content-Type` `application/json`, content equal to the one kept in step 1.

**What it verifies (TC-22):** an unknown or malformed id is answered `404` `ORDER_NOT_FOUND` (DoD-07).

1. `GET /api/v1/orders/ORD-0001` on an empty store → `404`, `Content-Type` `application/problem+json`, `$.status` `404`, `$.code` `ORDER_NOT_FOUND`, `$.detail` `Order ORD-0001 not found`.
2. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`; `GET /api/v1/orders/ORD-0002` → `404`, `$.detail` `Order ORD-0002 not found`.
3. `GET /api/v1/orders/abc` → `404`, `$.code` `ORDER_NOT_FOUND`, `$.detail` `Order abc not found`.

**What it verifies (TC-23):** the list holds only the customer's orders, newest first, also when all `createdAt` values are the same under the fixed clock (DoD-08).

1. `POST /api/v1/orders` four times: `C-1001`/`999000001`/`LARGE` (`ORD-0001`), `C-1002`/`999000005`/`SMALL` (`ORD-0002`), `C-1001`/`999000004`/`SMALL` (`ORD-0003`), `C-1001`/`999000002`/`MEDIUM` (`ORD-0004`), each → `201`.
2. `GET /api/v1/orders?customerId=C-1001` → `200`, `Content-Type` `application/json`, `$[*].orderId` equal to `ORD-0004`, `ORD-0003`, `ORD-0001` in this order; every `$[*].createdAt` is `2026-12-08T13:00:00Z`.
3. `GET /api/v1/orders?customerId=C-1002` → `200`, `$[*].orderId` equal to `ORD-0002`.

**What it verifies (TC-24):** an empty list and the refusal of a missing or malformed `customerId` (DoD-09).

1. `GET /api/v1/orders?customerId=C-3333` → `200`, body `[]`.
2. `GET /api/v1/orders` → `400`, `$.code` `VALIDATION_FAILED`, `$.detail` `customerId is required`.
3. `GET /api/v1/orders?customerId=1001` → `400`, `$.code` `VALIDATION_FAILED`, `$.detail` `customerId must be C- followed by 4 digits`.

**What it verifies (TC-28):** the errors of the framework and an unexpected failure are problem answers with a generic code (FT-10, drift-01).

1. `DELETE /api/v1/orders/ORD-0001` → `405`, `application/problem+json`, `$.status` `405`, `$.code` `METHOD_NOT_ALLOWED`.
2. `GET /no-such-path` → `404`, `application/problem+json`, `$.status` `404`, `$.code` `NOT_FOUND`.
3. A controller call that throws an unexpected `RuntimeException` → `500`, `application/problem+json`, `$.code` `INTERNAL_ERROR`, `$.detail` `Unexpected error`.

#### `src/test/java/org/example/tariffchange/order/api/OrderWithoutPeersTest.java` (new)

**What it verifies:** with `ELIGIBILITY_SERVICE_URL` and `PRICING_SERVICE_URL` set to an address of a local listener that counts requests, a valid order is still answered `201` `ACCEPTED` with the same body, and the listener receives `0` requests; with the listener stopped, the next order is answered `201` too (DoD-02).
**How to run:** `@SpringBootTest` + `MockMvc` — `mvn -q verify -Dgroups=integration -Dtest=OrderWithoutPeersTest -Dsurefire.failIfNoSpecifiedTests=false`
**Fixtures and test data:** `FixedClockConfig` (see `[P-TEST-SUITE]`); a JDK `com.sun.net.httpserver.HttpServer` bound to a free port on `127.0.0.1` in `@BeforeAll`, with a context `/` that increments an `AtomicInteger` and answers `503`; `@DynamicPropertySource` sets `ELIGIBILITY_SERVICE_URL` and `PRICING_SERVICE_URL` to `http://127.0.0.1:<port>`; `@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)` and `@Tag("integration")` on the class
**Test cases:** `M1-1-01 a valid order needs no call to M2 or M3` (`m1_1_01_noOutgoingCall`) → `TC-25`, steps 7 and 8 of `TS-01`
**Prerequisite:** no external prerequisite; the listener runs inside the test JVM (the listener address is read at test time, so the `127.0.0.1` here is the test's own in-process address)

| TC-ID | What it verifies | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-25 | creating an order needs no M2 or M3 and attempts no outgoing call (DoD-02) | `POST` with the peer variables pointing at the counting listener, then a second `POST` with the listener stopped | `C-1001`/`999000001`/`LARGE`, then `C-1001`/`999000002`/`SMALL` | `201` `ORD-0001` `ACCEPTED`, listener counter `0`; then `201` `ORD-0002` |

**What it verifies (TC-25):** creating an order does not depend on M2 or M3 and attempts no outgoing call (DoD-02, TMP-01).

1. Start the listener; the counter is `0`.
2. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`, `$.orderId` `ORD-0001`, `$.status` `ACCEPTED`, `$.reasons` empty array, `$.price` `null`.
3. The counter of the listener is `0` — no request reached M2 or M3.
4. Stop the listener.
5. `POST /api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000002", "targetTariff": "SMALL" }` → `201`, `$.orderId` `ORD-0002`, `$.status` `ACCEPTED`.

#### `src/test/java/org/example/tariffchange/order/ServiceStartupTest.java` (new)

**What it verifies:** the application started on the configured port `8080` answers `GET /health` with `OK` and `GET /actuator/info` with the version of the `VERSION` file, writes the startup line and the result lines as JSON lines, and prints no Spring banner — the proof of the four configuration keys `server.port`, `management.endpoints.web.exposure.include`, `logging.structured.format.console` and `spring.main.banner-mode` (supporting the engineering rules of HLD section 7.1).
**How to run:** `@SpringBootTest(webEnvironment = DEFINED_PORT)` + `OutputCaptureExtension` + `TestRestTemplate` — `mvn -q verify -Dgroups=integration -Dtest=ServiceStartupTest -Dsurefire.failIfNoSpecifiedTests=false`
**Fixtures and test data:** the `VERSION` file in the repository root, read with `Files.readString(Path.of("VERSION")).trim()` (`0.1.0`); `FixedClockConfig` is not needed; `@ExtendWith(OutputCaptureExtension.class)`, `@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)` and `@Tag("integration")` on the class
**Test cases:** `M1-1-01 the service answers on port 8080 with health and build version` (`m1_1_01_healthAndInfoOnPort8080`) → `TC-26` · `M1-1-01 startup and result lines are JSON lines without a banner` (`m1_1_01_jsonLogsWithoutBanner`) → `TC-27`
**Prerequisite:** port `8080` is free on the machine; no external service

| TC-ID | What it verifies | Scenario | Input | Expected output |
|---|---|---|---|---|
| TC-26 | the service listens on `8080`, answers the health call and reports the build version (`server.port`, `management.endpoints.web.exposure.include`) | `GET /health`, `GET /actuator/info` on `http://localhost:8080` | no body | `200` `text/plain` `OK`; `200` with `build.version` equal to the content of `VERSION` (`0.1.0`) |
| TC-27 | the console has JSON lines and no banner (`logging.structured.format.console`, `spring.main.banner-mode`) | read the captured output after the start and after one `POST` | `C-1001`/`999000001`/`LARGE` | a line starting with `{` that holds `order-service started version=0.1.0 pricing=off`; a line starting with `{` that holds `ORDER_ACCEPTED orderId=ORD-0001 customerId=C-1001`; no `:: Spring Boot ::` |

**What it verifies (TC-26):** the service listens on `8080` and exposes the health text and the build version (`server.port`, `management.endpoints.web.exposure.include`).

1. `GET http://localhost:8080/health` → `200`, `Content-Type` starting with `text/plain`, body `OK`.
2. `GET http://localhost:8080/actuator/info` → `200`, `$.build.version` equal to the trimmed content of `VERSION` (`0.1.0`).

**What it verifies (TC-27):** the console output is made of JSON lines and has no banner (`logging.structured.format.console`, `spring.main.banner-mode`).

1. After the context started, the captured output holds a line that starts with `{` and contains `order-service started version=0.1.0 pricing=off`.
2. `POST http://localhost:8080/api/v1/orders` `{ "customerId": "C-1001", "phoneNumber": "999000001", "targetTariff": "LARGE" }` → `201`; the captured output then holds a line that starts with `{` and contains `ORDER_ACCEPTED orderId=ORD-0001 customerId=C-1001`.
3. The captured output does not contain `:: Spring Boot ::`.

### E2E tests

No E2E test is planned: `Q02` closed the strategy as unit and integration in one JVM, the trial has no environment, and `DoD-10` is `[outside the cycle: the post-merge pipeline runs the end-to-end tests against the deployed service]`. The Playwright API scenario of LLD section 7 belongs to the pipeline after the merge.

## Execution order

1. `[P-BUILD]` — create the Maven build, `VERSION`, the formatting configuration; check that `mvn -q -DskipTests package` works.
2. `[P-TEST-SUITE]` — write `FixedClockConfig`.
3. RED — write `OrderRulesTest` and `OrderServiceTest` (`TC-01` … `TC-16`) with the stubs of `[P-DOMAIN]` and `[P-STORE]` that make them compile and fail.
4. GREEN — implement `[P-STORE]` and `[P-DOMAIN]`; run `mvn -q test -Dgroups=unit`.
5. RED — write `OrderApiTest`, `OrderWithoutPeersTest` and `ServiceStartupTest` (`TC-17` … `TC-27`).
6. GREEN — implement `[P-APP]` and `[P-API]`; run `mvn -q spotless:apply`, then `mvn -q verify -Dgroups=integration`.
7. `[P-CONVENTIONS]` and `[P-README]` — bring the real commands, the port and the README in.
8. Manual `[CHECK]` — run `TS-01` … `TS-07` against the packaged jar (`E2E infrastructure`, steps 1–4, around each scenario).
9. Validation — run both categories of the machine-readable run table (`mvn -q test -Dgroups=unit`, `mvn -q verify -Dgroups=integration`).

No step runs in a non-local environment, so there is no installing step before the validation.

## Verification strategy

- Unit, one class: `mvn -q test -Dgroups=unit -Dtest=OrderRulesTest -Dsurefire.failIfNoSpecifiedTests=false` and `mvn -q test -Dgroups=unit -Dtest=OrderServiceTest -Dsurefire.failIfNoSpecifiedTests=false`
- Unit, the whole category: `mvn -q test -Dgroups=unit`
- Integration, one class: `mvn -q verify -Dgroups=integration -Dtest=OrderApiTest -Dsurefire.failIfNoSpecifiedTests=false`, `mvn -q verify -Dgroups=integration -Dtest=OrderWithoutPeersTest -Dsurefire.failIfNoSpecifiedTests=false` and `mvn -q verify -Dgroups=integration -Dtest=ServiceStartupTest -Dsurefire.failIfNoSpecifiedTests=false`
- Integration, the whole category: `mvn -q verify -Dgroups=integration`
- Formatting before the build: `mvn -q spotless:apply`
- Manual: `TS-01` … `TS-07` with the start and stop commands of `E2E infrastructure`.
- The cycle has no TypeScript, so no typecheck command applies.

## Risks and decision points

- The in-memory store loses every order on restart, and two identical requests at the same moment may both be saved (accepted POC limitation); the `synchronized` store methods only keep the map and the counter consistent.
- The 4-digit id counter ends at `ORD-9999`; the behavior beyond it is not defined (accepted POC limitation).
- TMP-01 makes every valid order `ACCEPTED` without asking M2: this version is not a finished product; cycle 02 removes the stand-in (the removal item is in the roadmap).
- The first build downloads the dependencies from Maven Central; the pinned plugin versions (`spotless-maven-plugin` `3.12.0`, `versions-maven-plugin` `2.26.0`) were the latest releases when the plan was written, and the first `mvn` run shows whether they resolve.
- Spring Boot `3.5.16` is the latest release of the 3.x line named by `conventions.md` (`Spring Boot 3`); the 4.x line is not used.
- Test side: `@DirtiesContext` after every integration test method restarts the Spring context each time, so the integration category runs slower; this is accepted for a handful of small methods and keeps the id sequence deterministic, and `TC-19` bundles the 20 invalid inputs into one method for the same reason.
- Test side: `ServiceStartupTest` binds the fixed port `8080`; a service already running on that port (for example from a manual scenario that was not stopped) makes the integration category fail with an address-in-use error that is an environment problem, not a defect — `E2E infrastructure` step 4 stops the manual instance.
- Test side: the unit and integration categories write into the same `target/surefire-reports` folder; the Preparation cell of both rows of the machine-readable run table removes the folder, so the counts of one category do not include the other.
- Test side: `OutputCaptureExtension` reads the console of the whole JVM; `TC-27` looks for its lines by their exact text, so lines of earlier tests do not disturb it, but a change of the log message wording in `[P-APP]` or `[P-DOMAIN]` has to be repeated in the test.
- Test side: the manual `TS-07` step 11 cannot force two orders into the same second by hand; `TC-15` and `TC-23` prove the same-instant ordering with a fixed clock, and the manual step is a best-effort check.
- Test side: the `HttpServer` of `TC-25` proves only that no request arrives at the address that `ELIGIBILITY_SERVICE_URL` and `PRICING_SERVICE_URL` name; the service does not read these variables in this cycle, so the test is a guard of the TMP-01 stand-in (a call added by mistake before cycle 02 would show as a counter above `0`), not a detector of a call to an arbitrary host.

### Decisions and simpler alternatives

| Decision | Chosen solution | Rejected simpler alternative | Why it is not enough |
|---|---|---|---|
| `[P-API]` — reading the request body | the raw body is parsed with Jackson into a tree and checked field by field in `domain` | a typed request DTO with Bean Validation (`spring-boot-starter-validation`) | Jackson turns `"customerId": 1001` into the string `"1001"`, which would pass the format check, but the spec (FT-06) wants `400` for a field that is not a string; a typed DTO also answers `415` for a content type other than JSON and `400` for the non-object body only through extra handlers |
| `[P-STORE]` — the stored type | `store` has its own flat record `StoredOrder` and `domain` maps it to `Order` | `store` imports and keeps the domain `Order` | the `Architecture` table lets `store` call nothing, so a `store` → `domain` dependency would break the layer rule |
| `[P-BUILD]` — selecting the test categories | JUnit 5 `@Tag` plus the Surefire property `-Dgroups` (the commands of `conventions.md`) | separate source folders or the Failsafe plugin for the integration tests | the project-level commands `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration` are already fixed in `conventions.md` and select by group; the tags need no extra plugin |
| `[P-BUILD]` — dependencies | three Spring Boot starters and two build plugins besides the Spring Boot plugin | the plain JDK `HttpServer` without Spring | `conventions.md` fixes Spring Boot 3 (web) as the framework; actuator gives `/actuator/info` with `build.version` required by the engineering rules |

## Changes

| drift | reason category | what changed | approved by | date | drift file |
|---|---|---|---|---|---|
| drift-01 | missed | `[P-API]` catch-all handler and generic codes (FT-10), `[P-README]` debug address `127.0.0.1:5005`, new test case `TC-28`, a Spec coverage row for FT-10 | non-interactive validation run (approved in advance) | 2026-12-10 | `plan-drift-01.md` |
