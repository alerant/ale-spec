package org.example.tariffchange.order.domain;

/** The line already has an ACCEPTED order; the message is the detail text. */
public class DuplicateOrderException extends RuntimeException {

  public DuplicateOrderException(String detail) {
    super(detail);
  }
}
