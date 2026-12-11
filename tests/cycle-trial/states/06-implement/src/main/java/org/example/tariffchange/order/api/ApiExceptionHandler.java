package org.example.tariffchange.order.api;

import org.example.tariffchange.order.domain.DuplicateOrderException;
import org.example.tariffchange.order.domain.OrderNotFoundException;
import org.example.tariffchange.order.domain.ValidationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** Turns the domain exceptions into application/problem+json answers. */
@RestControllerAdvice
public class ApiExceptionHandler {

  private static final Logger LOG = LoggerFactory.getLogger(ApiExceptionHandler.class);

  @ExceptionHandler(ValidationException.class)
  ResponseEntity<ProblemBody> validation(ValidationException e) {
    return problem(HttpStatus.BAD_REQUEST, "VALIDATION_FAILED", e.getMessage());
  }

  @ExceptionHandler(DuplicateOrderException.class)
  ResponseEntity<ProblemBody> duplicate(DuplicateOrderException e) {
    return problem(HttpStatus.CONFLICT, "DUPLICATE_ORDER", e.getMessage());
  }

  @ExceptionHandler(OrderNotFoundException.class)
  ResponseEntity<ProblemBody> notFound(OrderNotFoundException e) {
    return problem(HttpStatus.NOT_FOUND, "ORDER_NOT_FOUND", e.getMessage());
  }

  // Logs one result line "<code> <detail>" and builds the answer.
  private static ResponseEntity<ProblemBody> problem(
      HttpStatus status, String code, String detail) {
    LOG.info("{} {}", code, detail);
    return ResponseEntity.status(status)
        .contentType(MediaType.APPLICATION_PROBLEM_JSON)
        .body(new ProblemBody(status.value(), code, detail));
  }
}
