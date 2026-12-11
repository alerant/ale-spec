> **Covered:** up to cycle-01 · **Last updated:** cycle-01 (2026-12-10) · **Generator/scope:** as-built description of the behavior of order-service: every user-facing flow and state of the system; source: src/ and the closed spec.md of cycle-01 (DS19).

# order-service — Operational overview

> Detailed change log: [CHANGELOG.md](./CHANGELOG.md). Deviations from the design: [design-drift.md](./design-drift.md). How it is built and runs: [architecture.md](./architecture.md).

## What the system does (summary)

order-service (M1) saves a customer's tariff change order for a phone line, returns a saved order by its id, and lists a customer's orders, newest first. The input is validated, and a second order for the same line is refused. Orders are kept in memory only: they are lost when the service stops.

The service is one synchronous HTTP service. In cycle 01 it makes no outgoing call: every valid order is saved as `ACCEPTED` without a price. This is the temporary behavior TMP-01, which stands in for the eligibility decision of M2 and the price of M3. The eligibility check, the rejection, the price and the cancellation are not built yet.

## Capabilities and flows

### Create an order

The three input fields are checked first (format), then the duplicate rule of the line (customer and phone number together). A saved order gets the next id `ORD-nnnn`, the status `ACCEPTED`, no reasons, no price, and `createdAt` as the UTC time truncated to seconds.

- A refused request (`400` or `409`) saves nothing and uses up no id.
- The request does not depend on any other service.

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

### Get an order by id

- `200` and the order, with the same content as at creation (including `createdAt`).
- `404` `ORDER_NOT_FOUND` for an id that no order has, and for a malformed id.

```mermaid
sequenceDiagram
  participant C as Client
  participant M1 as M1 order-service
  C->>M1: GET /api/v1/orders/{orderId}
  alt the order exists
    M1-->>C: 200 the order
  else no order has that id, or the id is malformed
    M1-->>C: 404 ORDER_NOT_FOUND
  end
```

### List the orders of a customer

- `customerId` must be a valid id (`C-` followed by 4 digits). A missing or wrongly formatted parameter gets `400` `VALIDATION_FAILED`.
- A valid id gets `200` with the orders of that customer only, in the reverse order of saving (newest first), or `[]` if the customer has none. There is no paging.

```mermaid
sequenceDiagram
  participant C as Client
  participant M1 as M1 order-service
  C->>M1: GET /api/v1/orders?customerId=
  alt customerId missing or wrong format
    M1-->>C: 400 VALIDATION_FAILED
  else valid customerId
    M1-->>C: 200 the customer's orders, newest first ([] if none)
  end
```

### Health and build information (operations)

- `GET /health` answers `200` with the text `OK`; it calls nothing.
- `GET /actuator/info` answers `200` with the build information; `build.version` is the product version from `VERSION` (`0.1.0`).
- `GET /actuator/health` is exposed by the same configuration and answers the standard Spring Boot health status.

These operations endpoints are as-built extensions: they are not in docs/test-LLD.md, and the plan ties them to the engineering rules of the HLD (not a design deviation).

### Startup

When the application is ready, one line is written to the console: `order-service started version=<VERSION> pricing=off`. The version comes from the build information. `pricing` is fixed to `off` in cycle 01, because the pricing service is not read yet.

### Error answers

Every error answer is `application/problem+json` with the fields `status`, `code` and `detail`. The domain answers are `400` `VALIDATION_FAILED`, `409` `DUPLICATE_ORDER` and `404` `ORDER_NOT_FOUND`. Framework answers keep their status and get the status name as `code`, for example `NOT_FOUND` for an unknown path and `METHOD_NOT_ALLOWED` for an unsupported method; their `detail` is the standard reason phrase of the status. An unexpected failure is `500` with the code `INTERNAL_ERROR` and the fixed detail `Unexpected error`; its cause is logged, not returned. The full contract is in the section Technical contracts of architecture.md.

## State model

- **Order status:** only `ACCEPTED` exists in cycle 01. `REJECTED` and `CANCELLED` come with later cycles. A saved order stays `ACCEPTED`; there is no transition yet.

```mermaid
stateDiagram-v2
  [*] --> ACCEPTED: valid request saved (TMP-01, M2 not asked)
  ACCEPTED --> [*]
```

- **Order store:** an in-memory map in the order of saving. The id counter starts at `1` in each process and advances only when an order is saved. Everything is lost on restart.
- **Duplicate rule:** a line (customer id and phone number) that already has an `ACCEPTED` order cannot get a second one. Two identical requests arriving at the very same moment are not guarded against (accepted limitation).

## Endpoint inventory

Network interface: HTTP on port `8080`, no authentication.

| Method and path | Answers | Notes |
|---|---|---|
| `POST /api/v1/orders` | `201` the saved order · `400` `VALIDATION_FAILED` · `409` `DUPLICATE_ORDER` · `500` `INTERNAL_ERROR` | body: a JSON object with `customerId`, `phoneNumber`, `targetTariff` |
| `GET /api/v1/orders/{orderId}` | `200` the order · `404` `ORDER_NOT_FOUND` | malformed ids are `404` too |
| `GET /api/v1/orders?customerId=` | `200` the list, newest first · `400` `VALIDATION_FAILED` | no paging |
| `GET /health` | `200` `OK` (text/plain) | operations endpoint, not in docs/test-LLD.md |
| `GET /actuator/info` | `200` build information | exposed by configuration |
| `GET /actuator/health` | `200` health status | exposed by configuration |

Framework answers for unknown paths and unsupported methods are listed under Error answers. Not in cycle 01: the calls to M2 and M3, the `422` and `503` answers, and the cancel endpoint (roadmap cycles 02 and 03).
