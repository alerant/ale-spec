package org.example.tariffchange.order.api;

import org.example.tariffchange.order.domain.DuplicateOrderException;
import org.example.tariffchange.order.domain.OrderNotFoundException;
import org.example.tariffchange.order.domain.ValidationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.ErrorResponse;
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

  // Framework errors (405 unsupported method, 404 unknown path, 415 ...) keep their own status;
  // the code is the generic HTTP status name (for example NOT_FOUND, METHOD_NOT_ALLOWED), and the
  // detail is the standard reason phrase of the status, never the raw exception message (it may
  // carry parser text). Any other exception is answered 500 INTERNAL_ERROR with a fixed detail,
  // the cause is logged.
  @ExceptionHandler(Exception.class)
  ResponseEntity<ProblemBody> fallback(Exception e) {
    if (e instanceof ErrorResponse error) {
      HttpStatus status = HttpStatus.resolve(error.getStatusCode().value());
      if (status != null) {
        return problem(status, status.name(), status.getReasonPhrase());
      }
    }
    LOG.error("Unexpected error", e);
    return problem(HttpStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "Unexpected error");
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
