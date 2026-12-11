package org.example.tariffchange.order.domain;

import java.time.Clock;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import org.example.tariffchange.order.store.OrderStore;
import org.example.tariffchange.order.store.StoredOrder;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/** The create, get and list use cases of the orders. */
@Service
public class OrderService {

  private static final Logger LOG = LoggerFactory.getLogger(OrderService.class);
  private static final String ACCEPTED = "ACCEPTED";

  private final OrderStore store;
  private final Clock clock;

  public OrderService(OrderStore store, Clock clock) {
    this.store = store;
    this.clock = clock;
  }

  /** Validates the body, applies the duplicate rule M1-R2 and saves a new ACCEPTED order. */
  public Order create(Map<String, Object> body) {
    // Format first, then the duplicate rule: an invalid request for an existing line is a 400.
    String customerId = OrderRules.customerId(body.get("customerId"));
    String phoneNumber = OrderRules.phoneNumber(body.get("phoneNumber"));
    String targetTariff = OrderRules.targetTariff(body.get("targetTariff"));

    if (store.existsByLineAndStatus(customerId, phoneNumber, ACCEPTED)) {
      throw new DuplicateOrderException("The line already has an ACCEPTED order");
    }

    // TMP-01: M2 is not asked yet (cycle 02)
    StoredOrder saved =
        store.save(
            customerId,
            phoneNumber,
            targetTariff,
            ACCEPTED,
            List.of(),
            Instant.now(clock).truncatedTo(ChronoUnit.SECONDS));
    Order order = toOrder(saved);
    LOG.info("ORDER_ACCEPTED orderId={} customerId={}", order.orderId(), order.customerId());
    return order;
  }

  /** Returns the order with the given id, or throws OrderNotFoundException. */
  public Order get(String orderId) {
    Order order =
        store
            .findById(orderId)
            .map(OrderService::toOrder)
            .orElseThrow(() -> new OrderNotFoundException("Order " + orderId + " not found"));
    LOG.info("ORDER_FOUND orderId={}", orderId);
    return order;
  }

  /** Lists the orders of a customer, newest first; the customerId is validated first. */
  public List<Order> listByCustomer(String customerId) {
    String validCustomerId = OrderRules.customerId(customerId);
    List<Order> orders =
        store.findByCustomerNewestFirst(validCustomerId).stream()
            .map(OrderService::toOrder)
            .toList();
    LOG.info("ORDERS_LISTED customerId={} count={}", validCustomerId, orders.size());
    return orders;
  }

  // The store keeps the status as text, the domain as an enum.
  private static Order toOrder(StoredOrder stored) {
    return new Order(
        stored.orderId(),
        stored.customerId(),
        stored.phoneNumber(),
        stored.targetTariff(),
        OrderStatus.valueOf(stored.status()),
        stored.reasons(),
        stored.createdAt());
  }
}
