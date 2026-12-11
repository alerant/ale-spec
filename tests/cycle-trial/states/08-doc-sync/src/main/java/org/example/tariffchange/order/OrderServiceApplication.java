package org.example.tariffchange.order;

import java.time.Clock;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

/** Entry point of the order service. */
@SpringBootApplication
public class OrderServiceApplication {

  /** Starts the service. */
  public static void main(String[] args) {
    SpringApplication.run(OrderServiceApplication.class, args);
  }

  /** The source of createdAt; a test replaces it with a fixed clock. */
  @Bean
  public Clock clock() {
    return Clock.systemUTC();
  }
}
