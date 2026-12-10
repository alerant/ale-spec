# Cycle 01: core — Plan

**Status:** `Ready for test planning`
**Code-plan gate:** analyze-gate-check --plan-code-only — PASS, 0 Must fix (2026-12-10)
**Gate:** _written by `03b-write-test-plan`_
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
  4. `ApiExceptionHandler` — `@RestControllerAdvice`; every handler returns `ResponseEntity<ProblemBody>` with `Content-Type: application/problem+json` and logs one result line `<code> <detail>` at `INFO`: `ValidationException` → `400`, code `VALIDATION_FAILED`; `DuplicateOrderException` → `409`, code `DUPLICATE_ORDER`; `OrderNotFoundException` → `404`, code `ORDER_NOT_FOUND`; the `detail` is the exception message.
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
- **Change details:** the sections: what the service does (saves, gets and lists tariff change orders, in memory); the build `mvn -q -DskipTests package`; the start `java -jar target/order-service-0.1.0.jar`; the port `8080`; the debug start `java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -jar target/order-service-0.1.0.jar`; the logs (JSON lines on stdout, the startup line `order-service started version=<VERSION> pricing=off`, the result lines `ORDER_ACCEPTED`, `ORDER_FOUND`, `ORDERS_LISTED`, `VALIDATION_FAILED`, `DUPLICATE_ORDER`, `ORDER_NOT_FOUND`); the test commands `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration`; the connections (none in this cycle: M2 and M3 are not called).

### [P-CONVENTIONS] The gate configuration moves with the build

- **Affected files:** `conventions.md` (sections `## Test execution`, `## Versioning`, `## Ports and services`)
- **Layer:** —
- **Purpose and rationale:** the rows that wait for the build get the real commands and the port of the service is recorded — because `run-tests.py`, the validation and the version bump read these sections, and a `planned —` row stops them. (Definition of done: supporting — the build system of the cycle, `[P-BUILD]`.)
- **Change details:**
  1. `## Test execution`, `### Project-level run table`: the `Command` cell of the `unit` row `planned — mvn -q test -Dgroups=unit` becomes `mvn -q test -Dgroups=unit`; that of the `integration` row `planned — mvn -q verify -Dgroups=integration` becomes `mvn -q verify -Dgroups=integration`; the other cells stay.
  2. `## Versioning`: the single row `| — | — | planned — mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false |` becomes `| order-service | — | mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false |`.
  3. `## Ports and services`: the empty row of the table becomes `| order-service | 8080 |`.
  4. The `## Test reporting` table already names `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration` with the artifact `target/surefire-reports/*.xml`; it stays unchanged, the Surefire plugin of `[P-BUILD]` writes that path.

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
| `server.port` | `src/main/resources/application.yml`, value `8080` | read from the jar's `application.yml` | → 03b | — | — | the Spring Boot default, also `8080` | the TCP port the service listens on (`8080`) | → 03b |
| `management.endpoints.web.exposure.include` | `application.yml`, value `health,info` | read from `application.yml` | → 03b | — | — | only the Spring Boot default exposure (`health`): `/actuator/info` answers `404` | `info` in the list: `GET /actuator/info` answers `200` with `build.version` | → 03b |
| `logging.structured.format.console` | `application.yml`, value `logstash` | read from `application.yml` | → 03b | — | — | plain-text console lines instead of JSON lines | `logstash`: one JSON line per log event on stdout, the startup line and the result lines included | → 03b |
| `spring.main.banner-mode` | `application.yml`, value `off` | read from `application.yml` | → 03b | — | — | the Spring banner text is printed before the first JSON line | `off`: stdout holds only JSON lines | → 03b |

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

## Risks and decision points

- The in-memory store loses every order on restart, and two identical requests at the same moment may both be saved (accepted POC limitation); the `synchronized` store methods only keep the map and the counter consistent.
- The 4-digit id counter ends at `ORD-9999`; the behavior beyond it is not defined (accepted POC limitation).
- TMP-01 makes every valid order `ACCEPTED` without asking M2: this version is not a finished product; cycle 02 removes the stand-in (the removal item is in the roadmap).
- The first build downloads the dependencies from Maven Central; the pinned plugin versions (`spotless-maven-plugin` `3.12.0`, `versions-maven-plugin` `2.26.0`) were the latest releases when the plan was written, and the first `mvn` run shows whether they resolve.
- Spring Boot `3.5.16` is the latest release of the 3.x line named by `conventions.md` (`Spring Boot 3`); the 4.x line is not used.

### Decisions and simpler alternatives

| Decision | Chosen solution | Rejected simpler alternative | Why it is not enough |
|---|---|---|---|
| `[P-API]` — reading the request body | the raw body is parsed with Jackson into a tree and checked field by field in `domain` | a typed request DTO with Bean Validation (`spring-boot-starter-validation`) | Jackson turns `"customerId": 1001` into the string `"1001"`, which would pass the format check, but the spec (FT-06) wants `400` for a field that is not a string; a typed DTO also answers `415` for a content type other than JSON and `400` for the non-object body only through extra handlers |
| `[P-STORE]` — the stored type | `store` has its own flat record `StoredOrder` and `domain` maps it to `Order` | `store` imports and keeps the domain `Order` | the `Architecture` table lets `store` call nothing, so a `store` → `domain` dependency would break the layer rule |
| `[P-BUILD]` — selecting the test categories | JUnit 5 `@Tag` plus the Surefire property `-Dgroups` (the commands of `conventions.md`) | separate source folders or the Failsafe plugin for the integration tests | the project-level commands `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration` are already fixed in `conventions.md` and select by group; the tags need no extra plugin |
| `[P-BUILD]` — dependencies | three Spring Boot starters and two build plugins besides the Spring Boot plugin | the plain JDK `HttpServer` without Spring | `conventions.md` fixes Spring Boot 3 (web) as the framework; actuator gives `/actuator/info` with `build.version` required by the engineering rules |
