package org.example.tariffchange.order.api;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** The liveness endpoint; it calls no other class and no other module. */
@RestController
public class HealthController {

  /** Answers 200 with the text OK. */
  @GetMapping(value = "/health", produces = "text/plain")
  String health() {
    return "OK";
  }
}
