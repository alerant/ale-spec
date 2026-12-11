package org.example.tariffchange.order.domain;

import java.time.Instant;
import java.util.List;

/** A tariff change order as the domain layer sees it. */
public record Order(
    String orderId,
    String customerId,
    String phoneNumber,
    String targetTariff,
    OrderStatus status,
    List<String> reasons,
    Instant createdAt) {}
