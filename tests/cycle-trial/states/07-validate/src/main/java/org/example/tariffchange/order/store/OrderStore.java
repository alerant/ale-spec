package org.example.tariffchange.order.store;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.stereotype.Component;

/** The in-memory order store: orders in saving order and the counter of the order ids. */
@Component
public class OrderStore {

  private final Map<String, StoredOrder> orders = new LinkedHashMap<>();
  private int counter = 1;

  /** Saves an order under the next id; the counter advances only here. */
  public synchronized StoredOrder save(
      String customerId,
      String phoneNumber,
      String targetTariff,
      String status,
      List<String> reasons,
      Instant createdAt) {
    String orderId = String.format("ORD-%04d", counter);
    counter++;
    StoredOrder order =
        new StoredOrder(orderId, customerId, phoneNumber, targetTariff, status, reasons, createdAt);
    orders.put(orderId, order);
    return order;
  }

  /** Finds an order by its id. */
  public synchronized Optional<StoredOrder> findById(String orderId) {
    return Optional.ofNullable(orders.get(orderId));
  }

  /** Returns the orders of a customer in the reverse order of saving, not sorted by time. */
  public synchronized List<StoredOrder> findByCustomerNewestFirst(String customerId) {
    List<StoredOrder> result = new ArrayList<>();
    for (StoredOrder order : orders.values()) {
      if (order.customerId().equals(customerId)) {
        result.add(0, order);
      }
    }
    return result;
  }

  /** Tells whether the line (customer and phone number) has an order with the given status. */
  public synchronized boolean existsByLineAndStatus(
      String customerId, String phoneNumber, String status) {
    return orders.values().stream()
        .anyMatch(order ->
            order.customerId().equals(customerId)
                && order.phoneNumber().equals(phoneNumber)
                && order.status().equals(status));
  }
}
