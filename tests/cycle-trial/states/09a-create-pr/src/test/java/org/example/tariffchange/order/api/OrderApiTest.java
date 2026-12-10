package org.example.tariffchange.order.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.contains;
import static org.mockito.Mockito.doThrow;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.ArrayList;
import java.util.List;
import org.example.tariffchange.order.domain.OrderService;
import org.example.tariffchange.order.support.FixedClockConfig;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;

@SpringBootTest
@AutoConfigureMockMvc
@Import(FixedClockConfig.class)
@DirtiesContext(classMode = DirtiesContext.ClassMode.AFTER_EACH_TEST_METHOD)
@Tag("integration")
class OrderApiTest {

  private static final String LINE_1 =
      "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000001\", \"targetTariff\": \"LARGE\" }";

  @Autowired private MockMvc mvc;

  @MockitoSpyBean private OrderService orderService;

  private ResultActions create(String body) throws Exception {
    return mvc.perform(
        post("/api/v1/orders").contentType(MediaType.APPLICATION_JSON).content(body));
  }

  private static String order(String customerId, String phone, String tariff) {
    return "{ \"customerId\": \""
        + customerId
        + "\", \"phoneNumber\": \""
        + phone
        + "\", \"targetTariff\": \""
        + tariff
        + "\" }";
  }

  private ResultActions expectProblem(ResultActions result, int status, String code, String detail)
      throws Exception {
    return result
        .andExpect(status().is(status))
        .andExpect(content().contentTypeCompatibleWith("application/problem+json"))
        .andExpect(jsonPath("$.status").value(status))
        .andExpect(jsonPath("$.code").value(code))
        .andExpect(jsonPath("$.detail").value(detail));
  }

  @Test
  @DisplayName("M1-1-01 a valid order is answered 201 with the complete order")
  void m1_1_01_createReturns201() throws Exception {
    create(LINE_1)
        .andExpect(status().isCreated())
        .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
        .andExpect(jsonPath("$.orderId").value("ORD-0001"))
        .andExpect(jsonPath("$.customerId").value("C-1001"))
        .andExpect(jsonPath("$.phoneNumber").value("999000001"))
        .andExpect(jsonPath("$.targetTariff").value("LARGE"))
        .andExpect(jsonPath("$.status").value("ACCEPTED"))
        .andExpect(jsonPath("$.reasons").isEmpty())
        .andExpect(jsonPath("$.price").value((Object) null))
        .andExpect(jsonPath("$.createdAt").value("2026-12-08T13:00:00Z"));
  }

  @Test
  @DisplayName("M1-1-01b ids are consecutive over HTTP")
  void m1_1_01b_idsConsecutive() throws Exception {
    create(order("C-1001", "999000001", "LARGE"))
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0001"));
    create(order("C-1001", "999000004", "SMALL"))
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0002"));
    create(order("C-1001", "12345", "LARGE")).andExpect(status().isBadRequest());
    create(order("C-1001", "999000001", "LARGE")).andExpect(status().isConflict());
    create(order("C-1001", "999000003", "MEDIUM"))
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0003"));
  }

  @Test
  @DisplayName("M1-1-02 every invalid input is answered 400 VALIDATION_FAILED and nothing is saved")
  void m1_1_02_invalidInputsRefused() throws Exception {
    String customerFormat = "customerId must be C- followed by 4 digits";
    String phoneFormat = "phoneNumber must be 9 digits";
    String tariffFormat = "targetTariff must be one of SMALL, MEDIUM, LARGE";
    String notObject = "request body must be a JSON object";
    List<String[]> cases = new ArrayList<>();
    cases.add(
        new String[] {
          "{ \"phoneNumber\": \"999000001\", \"targetTariff\": \"LARGE\" }",
          "customerId is required"
        });
    cases.add(
        new String[] {
          "{ \"customerId\": \"C-1001\", \"targetTariff\": \"LARGE\" }", "phoneNumber is required"
        });
    cases.add(
        new String[] {
          "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000001\" }",
          "targetTariff is required"
        });
    cases.add(
        new String[] {
          "{ \"customerId\": null, \"phoneNumber\": \"999000001\", \"targetTariff\": \"LARGE\" }",
          "customerId is required"
        });
    cases.add(
        new String[] {
          "{ \"customerId\": 1001, \"phoneNumber\": \"999000001\", \"targetTariff\": \"LARGE\" }",
          "customerId must be a string"
        });
    cases.add(new String[] {order("c-1001", "999000001", "LARGE"), customerFormat});
    cases.add(new String[] {order("X-1001", "999000001", "LARGE"), customerFormat});
    cases.add(new String[] {order("C-100", "999000001", "LARGE"), customerFormat});
    cases.add(new String[] {order("C-10012", "999000001", "LARGE"), customerFormat});
    cases.add(new String[] {order("C-10A1", "999000001", "LARGE"), customerFormat});
    cases.add(new String[] {order("C-1001", "99900000", "LARGE"), phoneFormat});
    cases.add(new String[] {order("C-1001", "9990000011", "LARGE"), phoneFormat});
    cases.add(new String[] {order("C-1001", "99900000A", "LARGE"), phoneFormat});
    cases.add(
        new String[] {
          "{ \"customerId\": \"C-1001\", \"phoneNumber\": 999000001, \"targetTariff\": \"LARGE\" }",
          "phoneNumber must be a string"
        });
    cases.add(new String[] {order("C-1001", "999000001", "HUGE"), tariffFormat});
    cases.add(new String[] {order("C-1001", "999000001", "large"), tariffFormat});
    cases.add(new String[] {order("C-1001", "999000001", " LARGE"), tariffFormat});
    cases.add(new String[] {"{}", "customerId is required"});
    cases.add(new String[] {"[]", notObject});
    cases.add(new String[] {"this is not json", notObject});
    assertThat(cases).hasSize(20);

    for (String[] testCase : cases) {
      expectProblem(create(testCase[0]), 400, "VALIDATION_FAILED", testCase[1]);
    }

    mvc.perform(get("/api/v1/orders").param("customerId", "C-1001"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$").isEmpty());
    create(LINE_1)
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0001"));
    create(
            "{ \"customerId\": \"C-1001\", \"phoneNumber\": \"999000003\", "
                + "\"targetTariff\": \"MEDIUM\", \"note\": \"unknown extra field\" }")
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0002"));
  }

  @Test
  @DisplayName("errors outside the domain are answered in the problem format with a code")
  void frameworkErrorsUseProblemFormat() throws Exception {
    mvc.perform(delete("/api/v1/orders/ORD-0001"))
        .andExpect(status().isMethodNotAllowed())
        .andExpect(content().contentTypeCompatibleWith("application/problem+json"))
        .andExpect(jsonPath("$.status").value(405))
        .andExpect(jsonPath("$.code").value("METHOD_NOT_ALLOWED"))
        .andExpect(jsonPath("$.detail").isNotEmpty());
    mvc.perform(get("/no-such-path"))
        .andExpect(status().isNotFound())
        .andExpect(content().contentTypeCompatibleWith("application/problem+json"))
        .andExpect(jsonPath("$.status").value(404))
        .andExpect(jsonPath("$.code").value("NOT_FOUND"))
        .andExpect(jsonPath("$.detail").value("Not Found"));
    mvc.perform(delete("/api/v1/orders/ORD-0001"))
        .andExpect(status().isMethodNotAllowed())
        .andExpect(jsonPath("$.detail").value("Method Not Allowed"));
    // TC-28: an unexpected RuntimeException from the handling is the catch-all 500 answer.
    doThrow(new IllegalStateException("db password=secret")).when(orderService).get("ORD-0001");
    expectProblem(
        mvc.perform(get("/api/v1/orders/ORD-0001")), 500, "INTERNAL_ERROR", "Unexpected error");
  }

  @Test
  @DisplayName("M1-1-03 a second order for the same line is answered 409 DUPLICATE_ORDER")
  void m1_1_03_duplicateIs409() throws Exception {
    create(LINE_1)
        .andExpect(status().isCreated())
        .andExpect(jsonPath("$.orderId").value("ORD-0001"));
    expectProblem(create(LINE_1), 409, "DUPLICATE_ORDER", "The line already has an ACCEPTED order");
    create(order("C-1001", "999000001", "SMALL"))
        .andExpect(status().isConflict())
        .andExpect(jsonPath("$.code").value("DUPLICATE_ORDER"));
    mvc.perform(get("/api/v1/orders/ORD-0001"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.targetTariff").value("LARGE"));
    mvc.perform(get("/api/v1/orders").param("customerId", "C-1001"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.length()").value(1));
    create(order("C-1001", "999000002", "LARGE")).andExpect(status().isCreated());
    create(order("C-1002", "999000001", "LARGE")).andExpect(status().isCreated());
    create(order("C-1001", "999000001", "HUGE"))
        .andExpect(status().isBadRequest())
        .andExpect(jsonPath("$.code").value("VALIDATION_FAILED"));
  }

  @Test
  @DisplayName("M1-1-04 get by id returns the order as created")
  void m1_1_04_getById() throws Exception {
    String created =
        create(LINE_1)
            .andExpect(status().isCreated())
            .andReturn()
            .getResponse()
            .getContentAsString();

    mvc.perform(get("/api/v1/orders/ORD-0001"))
        .andExpect(status().isOk())
        .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
        .andExpect(content().json(created, true));
  }

  @Test
  @DisplayName("M1-1-05 an unknown or malformed id is answered 404 ORDER_NOT_FOUND")
  void m1_1_05_unknownIdIs404() throws Exception {
    expectProblem(
        mvc.perform(get("/api/v1/orders/ORD-0001")),
        404,
        "ORDER_NOT_FOUND",
        "Order ORD-0001 not found");
    create(LINE_1).andExpect(status().isCreated());
    expectProblem(
        mvc.perform(get("/api/v1/orders/ORD-0002")),
        404,
        "ORDER_NOT_FOUND",
        "Order ORD-0002 not found");
    expectProblem(
        mvc.perform(get("/api/v1/orders/abc")), 404, "ORDER_NOT_FOUND", "Order abc not found");
  }

  @Test
  @DisplayName("M1-1-06 the list is newest first and only for the customer")
  void m1_1_06_listNewestFirst() throws Exception {
    create(order("C-1001", "999000001", "LARGE")).andExpect(status().isCreated());
    create(order("C-1002", "999000005", "SMALL")).andExpect(status().isCreated());
    create(order("C-1001", "999000004", "SMALL")).andExpect(status().isCreated());
    create(order("C-1001", "999000002", "MEDIUM")).andExpect(status().isCreated());

    mvc.perform(get("/api/v1/orders").param("customerId", "C-1001"))
        .andExpect(status().isOk())
        .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
        .andExpect(jsonPath("$[*].orderId", contains("ORD-0004", "ORD-0003", "ORD-0001")))
        .andExpect(
            jsonPath(
                "$[*].createdAt",
                contains("2026-12-08T13:00:00Z", "2026-12-08T13:00:00Z", "2026-12-08T13:00:00Z")));
    mvc.perform(get("/api/v1/orders").param("customerId", "C-1002"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$[*].orderId", contains("ORD-0002")));
  }

  @Test
  @DisplayName("M1-1-06 an empty or invalid list query")
  void m1_1_06_listEmptyAndInvalid() throws Exception {
    mvc.perform(get("/api/v1/orders").param("customerId", "C-3333"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$").isEmpty());
    expectProblem(
        mvc.perform(get("/api/v1/orders")), 400, "VALIDATION_FAILED", "customerId is required");
    expectProblem(
        mvc.perform(get("/api/v1/orders").param("customerId", "1001")),
        400,
        "VALIDATION_FAILED",
        "customerId must be C- followed by 4 digits");
  }
}
