package org.example.tariffchange.order.api;

import java.time.format.DateTimeFormatter;
import java.util.List;
import org.example.tariffchange.order.domain.Order;

/** The JSON shape of an order; price is always null in this cycle. */
public record OrderResponse(
    String orderId,
    String customerId,
    String phoneNumber,
    String targetTariff,
    String status,
    List<String> reasons,
    Object price,
    String createdAt) {

  /** Maps a domain order to its JSON shape. */
  static OrderResponse from(Order order) {
    return new OrderResponse(
        order.orderId(),
        order.customerId(),
        order.phoneNumber(),
        order.targetTariff(),
        order.status().name(),
        order.reasons(),
        null,
        DateTimeFormatter.ISO_INSTANT.format(order.createdAt()));
  }
}
