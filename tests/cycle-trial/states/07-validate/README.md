# order-service

## What it does

The order service saves, gets and lists tariff change orders. The orders are kept in memory and are lost when the service stops.

## Build

```bash
mvn -q -DskipTests package
```

## Startup

```bash
java -jar target/order-service-0.1.0.jar
```

## Port

The service listens on port `8080`.

## Debug

```bash
java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:5005 -jar target/order-service-0.1.0.jar
```

The debugger attaches to port `5005`.

## Logs

The logs are JSON lines on stdout.

- The startup line: `order-service started version=<VERSION> pricing=off`.
- The result lines, all at INFO level: `ORDER_ACCEPTED`, `ORDER_FOUND`, `ORDERS_LISTED`, `VALIDATION_FAILED`, `DUPLICATE_ORDER`, `ORDER_NOT_FOUND`.

## Tests

```bash
mvn -q test -Dgroups=unit
mvn -q verify -Dgroups=integration
```

## Connections

None in this cycle: the service calls no other component, and M2 and M3 are not called.
