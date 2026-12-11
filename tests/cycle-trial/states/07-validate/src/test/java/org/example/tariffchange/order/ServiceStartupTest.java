package org.example.tariffchange.order;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.test.annotation.DirtiesContext;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.DEFINED_PORT)
@ExtendWith(OutputCaptureExtension.class)
@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)
@Tag("integration")
class ServiceStartupTest {

  private static final String BASE = "http://localhost:8080";

  @Autowired private TestRestTemplate rest;

  @Test
  @DisplayName("M1-1-01 the service answers on port 8080 with health and build version")
  void m1_1_01_healthAndInfoOnPort8080() throws IOException {
    ResponseEntity<String> health = rest.getForEntity(BASE + "/health", String.class);
    assertThat(health.getStatusCode().value()).isEqualTo(200);
    assertThat(health.getHeaders().getContentType().toString()).startsWith("text/plain");
    assertThat(health.getBody()).isEqualTo("OK");

    String version = Files.readString(Path.of("VERSION")).trim();
    ResponseEntity<Map> info = rest.getForEntity(BASE + "/actuator/info", Map.class);
    assertThat(info.getStatusCode().value()).isEqualTo(200);
    Map<?, ?> build = (Map<?, ?>) info.getBody().get("build");
    assertThat(build.get("version")).isEqualTo(version);
  }

  @Test
  @DisplayName("M1-1-01 startup and result lines are JSON lines without a banner")
  void m1_1_01_jsonLogsWithoutBanner(CapturedOutput output) throws IOException {
    String version = Files.readString(Path.of("VERSION")).trim();
    assertThat(output.getAll().lines())
        .anyMatch(line ->
            line.startsWith("{")
                && line.contains("order-service started version=" + version + " pricing=off"));

    HttpHeaders headers = new HttpHeaders();
    headers.setContentType(MediaType.APPLICATION_JSON);
    String body =
        "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000001\", \"targetTariff\": \"LARGE\" }";
    ResponseEntity<String> created =
        rest.postForEntity(BASE + "/api/v1/orders", new HttpEntity<>(body, headers), String.class);
    assertThat(created.getStatusCode().value()).isEqualTo(201);

    assertThat(output.getAll().lines())
        .anyMatch(line ->
            line.startsWith("{")
                && line.contains("ORDER_ACCEPTED orderId=ORD-0001 customerId=C-1001"));
    assertThat(output.getAll()).doesNotContain(":: Spring Boot ::");
  }
}
