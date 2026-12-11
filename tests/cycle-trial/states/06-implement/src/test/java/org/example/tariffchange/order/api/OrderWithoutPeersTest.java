package org.example.tariffchange.order.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.util.concurrent.atomic.AtomicInteger;
import org.example.tariffchange.order.support.FixedClockConfig;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
@Import(FixedClockConfig.class)
@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)
@Tag("integration")
class OrderWithoutPeersTest {

  private static final AtomicInteger REQUESTS = new AtomicInteger();
  private static HttpServer peer;

  @Autowired private MockMvc mvc;

  @BeforeAll
  static void startPeer() throws IOException {
    peer = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0);
    peer.createContext(
        "/",
        exchange -> {
          REQUESTS.incrementAndGet();
          exchange.sendResponseHeaders(503, -1);
          exchange.close();
        });
    peer.start();
  }

  @AfterAll
  static void stopPeer() {
    peer.stop(0);
  }

  @DynamicPropertySource
  static void peerUrls(DynamicPropertyRegistry registry) throws IOException {
    // The listener must exist before the context starts, so it is created here when needed.
    if (peer == null) {
      startPeer();
    }
    String url = "http://127.0.0.1:" + peer.getAddress().getPort();
    registry.add("ELIGIBILITY_SERVICE_URL", () -> url);
    registry.add("PRICING_SERVICE_URL", () -> url);
  }

  @Test
  @DisplayName("M1-1-01 a valid order needs no call to M2 or M3")
  void m1_1_01_noOutgoingCall() throws Exception {
    assertThat(REQUESTS.get()).isZero();

    mvc.perform(
            post("/api/v1/orders")
                .contentType(MediaType.APPLICATION_JSON)
                .content(
                    "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000001\","
                        + " \"targetTariff\": \"LARGE\" }"))
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0001"))
        .andExpect(jsonPath("$.status").value("ACCEPTED"))
        .andExpect(jsonPath("$.reasons").isEmpty())
        .andExpect(jsonPath("$.price").value((Object) null));
    assertThat(REQUESTS.get()).isZero();

    peer.stop(0);

    mvc.perform(
            post("/api/v1/orders")
                .contentType(MediaType.APPLICATION_JSON)
                .content(
                    "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000002\","
                        + " \"targetTariff\": \"SMALL\" }"))
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0002"))
        .andExpect(jsonPath("$.status").value("ACCEPTED"));
  }
}
