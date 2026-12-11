package org.example.tariffchange.order.domain;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import org.example.tariffchange.order.store.OrderStore;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

@Tag("unit")
class OrderServiceTest {

  private static final Instant NOW = Instant.parse("2026-12-08T13:00:00Z");

  private OrderService service;

  @BeforeEach
  void setUp() {
    service = new OrderService(new OrderStore(), Clock.fixed(NOW, ZoneOffset.UTC));
  }

  private static Map<String, Object> request(String customerId, String phone, String tariff) {
    return Map.of("customerId", customerId, "phoneNumber", phone, "targetTariff", tariff);
  }

  @Test
  @DisplayName("M1-1-01 a valid order is saved as ACCEPTED with the id ORD-0001")
  void m1_1_01_validOrderSaved() {
    Order order = service.create(request("C-1001", "999000001", "LARGE"));

    assertThat(order)
        .isEqualTo(
            new Order(
                "ORD-0001", "C-1001", "999000001", "LARGE", OrderStatus.ACCEPTED, List.of(), NOW));
  }

  @Test
  @DisplayName("M1-1-01b ids are consecutive and refused requests do not use them")
  void m1_1_01b_idsConsecutive() {
    Order first = service.create(request("C-1001", "999000001", "LARGE"));
    Order second = service.create(request("C-1001", "999000004", "SMALL"));
    assertThatThrownBy(() -> service.create(request("C-1001", "12345", "LARGE")))
        .isInstanceOf(ValidationException.class);
    assertThatThrownBy(() -> service.create(request("C-1001", "999000001", "LARGE")))
        .isInstanceOf(DuplicateOrderException.class);
    Order third = service.create(request("C-1001", "999000003", "MEDIUM"));

    assertThat(List.of(first.orderId(), second.orderId(), third.orderId()))
        .containsExactly("ORD-0001", "ORD-0002", "ORD-0003");
  }

  @Test
  @DisplayName("M1-1-02 a refused request saves nothing")
  void m1_1_02_refusedSavesNothing() {
    assertThatThrownBy(() -> service.create(Map.of()))
        .isInstanceOf(ValidationException.class)
        .hasMessage("customerId is required");

    assertThat(service.listByCustomer("C-1001")).isEmpty();
    assertThat(service.create(request("C-1001", "999000001", "LARGE")).orderId())
        .isEqualTo("ORD-0001");
  }

  @Test
  @DisplayName("M1-1-03 a second order for the same line is refused")
  void m1_1_03_duplicateRefused() {
    service.create(request("C-1001", "999000001", "LARGE"));

    assertThatThrownBy(() -> service.create(request("C-1001", "999000001", "LARGE")))
        .isInstanceOf(DuplicateOrderException.class)
        .hasMessage("The line already has an ACCEPTED order");
    assertThatThrownBy(() -> service.create(request("C-1001", "999000001", "SMALL")))
        .isInstanceOf(DuplicateOrderException.class);

    assertThat(service.get("ORD-0001").targetTariff()).isEqualTo("LARGE");
    assertThat(service.listByCustomer("C-1001")).hasSize(1);
  }

  @Test
  @DisplayName("M1-1-03 the line is customer and phone number together")
  void m1_1_03_lineIsCustomerAndPhone() {
    Order first = service.create(request("C-1001", "999000001", "LARGE"));
    Order otherPhone = service.create(request("C-1001", "999000002", "LARGE"));
    Order otherCustomer = service.create(request("C-1002", "999000001", "LARGE"));

    assertThat(List.of(first.orderId(), otherPhone.orderId(), otherCustomer.orderId()))
        .containsExactly("ORD-0001", "ORD-0002", "ORD-0003");
  }

  @Test
  @DisplayName("M1-1-03 validation comes before the duplicate rule")
  void m1_1_03_validationBeforeDuplicate() {
    service.create(request("C-1001", "999000001", "LARGE"));

    assertThatThrownBy(() -> service.create(request("C-1001", "999000001", "HUGE")))
        .isInstanceOf(ValidationException.class)
        .hasMessage("targetTariff must be one of SMALL, MEDIUM, LARGE");
  }

  @Test
  @DisplayName("M1-1-04 get returns the order as created")
  void m1_1_04_getReturnsOrder() {
    Order created = service.create(request("C-1001", "999000001", "LARGE"));

    assertThat(service.get("ORD-0001")).isEqualTo(created);
  }

  @Test
  @DisplayName("M1-1-05 an unknown or malformed id is not found")
  void m1_1_05_unknownIdNotFound() {
    assertThatThrownBy(() -> service.get("ORD-0001"))
        .isInstanceOf(OrderNotFoundException.class)
        .hasMessage("Order ORD-0001 not found");

    service.create(request("C-1001", "999000001", "LARGE"));

    assertThatThrownBy(() -> service.get("ORD-0002"))
        .isInstanceOf(OrderNotFoundException.class)
        .hasMessage("Order ORD-0002 not found");
    assertThatThrownBy(() -> service.get("abc"))
        .isInstanceOf(OrderNotFoundException.class)
        .hasMessage("Order abc not found");
  }

  @Test
  @DisplayName(
      "M1-1-06 the list is newest first and only for the customer, also within the same instant")
  void m1_1_06_listNewestFirst() {
    service.create(request("C-1001", "999000001", "LARGE"));
    service.create(request("C-1002", "999000005", "SMALL"));
    service.create(request("C-1001", "999000004", "SMALL"));
    service.create(request("C-1001", "999000002", "MEDIUM"));

    assertThat(service.listByCustomer("C-1001"))
        .extracting(Order::orderId)
        .containsExactly("ORD-0004", "ORD-0003", "ORD-0001");
    assertThat(service.listByCustomer("C-1002"))
        .extracting(Order::orderId)
        .containsExactly("ORD-0002");
  }

  @Test
  @DisplayName(
      "M1-1-06 the list is empty for a customer without orders and refuses a missing or malformed"
          + " customerId")
  void m1_1_06_listEmptyAndInvalid() {
    assertThat(service.listByCustomer("C-3333")).isEmpty();
    assertThatThrownBy(() -> service.listByCustomer(null))
        .isInstanceOf(ValidationException.class)
        .hasMessage("customerId is required");
    assertThatThrownBy(() -> service.listByCustomer("1001"))
        .isInstanceOf(ValidationException.class)
        .hasMessage("customerId must be C- followed by 4 digits");
  }
}
