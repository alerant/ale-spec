package org.example.tariffchange.order.domain;

/**
 * The input of a request has a missing field, a wrong format, or the body is not a JSON object; the
 * message is the detail text.
 */
public class ValidationException extends RuntimeException {

  public ValidationException(String detail) {
    super(detail);
  }
}
