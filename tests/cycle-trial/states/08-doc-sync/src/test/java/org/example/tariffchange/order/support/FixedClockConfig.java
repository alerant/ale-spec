package org.example.tariffchange.order.support;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;

/** Fixes the time source of the integration tests so that every order has the same createdAt. */
@TestConfiguration(proxyBeanMethods = false)
public class FixedClockConfig {

  public static final Instant NOW = Instant.parse("2026-12-08T13:00:00Z");

  @Bean
  @Primary
  Clock fixedClock() {
    return Clock.fixed(NOW, ZoneOffset.UTC);
  }
}
