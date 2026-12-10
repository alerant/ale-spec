package org.example.tariffchange.order;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.boot.info.BuildProperties;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

/** Writes the startup line once the application is ready. */
@Component
public class StartupLogger {

  private static final Logger LOG = LoggerFactory.getLogger(StartupLogger.class);

  private final ObjectProvider<BuildProperties> buildProperties;

  public StartupLogger(ObjectProvider<BuildProperties> buildProperties) {
    this.buildProperties = buildProperties;
  }

  /** Logs the version and the fixed pricing=off: the pricing service is not read in this cycle. */
  @EventListener(ApplicationReadyEvent.class)
  void logStarted() {
    BuildProperties properties = buildProperties.getIfAvailable();
    String version = properties != null ? properties.getVersion() : "unknown";
    LOG.info("order-service started version={} pricing=off", version);
  }
}
