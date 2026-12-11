package org.example.tariffchange.order.domain;

/** No order has the requested id; the message is the detail text. */
public class OrderNotFoundException extends RuntimeException {

  public OrderNotFoundException(String detail) {
    super(detail);
  }
}
