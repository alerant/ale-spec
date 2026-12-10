package org.example.tariffchange.order.store;

import java.time.Instant;
import java.util.List;

/**
 * An order as the store keeps it; the status is plain text so that store imports no domain type.
 */
public record StoredOrder(
    String orderId,
    String customerId,
    String phoneNumber,
    String targetTariff,
    String status,
    List<String> reasons,
    Instant createdAt) {}
