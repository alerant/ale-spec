# Test inventory — unit

_Generated index (`test-inventory-check.py --write-index`) — do not edit by hand; an item changes in its own file._

| ID | Title | Goal | Test file | State |
|---|---|---|---|---|
| [TI-U-0001](TI-U-0001.md) | The input rules refuse a missing, null, non-string or badly formatted customerId, phoneNumber or targetTariff, and return a valid value unchanged | it proves the input rules M1-R1 on the raw JSON values: every wrong customerId, phoneNumber or targetTariff throws ValidationException with the exact detail text, and a valid value comes back unchanged (exact comparison, no trimming, no case folding). | `src/test/java/org/example/tariffchange/order/domain/OrderRulesTest.java`, `target/surefire-reports/TEST-org.example.tariffchange.order.domain.OrderRulesTest.xml` | live |
| [TI-U-0002](TI-U-0002.md) | The order use cases save a valid order as ACCEPTED with the next id, save nothing for a refused request, refuse a second order for the same line, and list a customer's orders newest first | it proves the create, get and list use cases on a real in-memory store and a fixed clock: consecutive ids, a refused request uses no id, the duplicate rule works per line after validation, and the list is scoped to the customer and newest first, also within one clock instant. | `src/test/java/org/example/tariffchange/order/domain/OrderServiceTest.java`, `target/surefire-reports/TEST-org.example.tariffchange.order.domain.OrderServiceTest.xml` | live |
