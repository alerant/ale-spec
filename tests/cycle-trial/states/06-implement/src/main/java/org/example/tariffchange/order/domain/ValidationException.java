package org.example.tariffchange.order.domain;

/** The input of a request has a missing field or a wrong format; the message is the detail text. */
public class ValidationException extends RuntimeException {

  public ValidationException(String detail) {
    super(detail);
  }
}
