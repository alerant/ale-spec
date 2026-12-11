package org.example.tariffchange.order.api;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.List;
import java.util.Map;
import org.example.tariffchange.order.domain.Order;
import org.example.tariffchange.order.domain.OrderService;
import org.example.tariffchange.order.domain.ValidationException;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** The create, get and list endpoints of the orders. */
@RestController
@RequestMapping("/api/v1/orders")
public class OrderController {

  private static final String NOT_AN_OBJECT = "request body must be a JSON object";

  private final OrderService orderService;
  private final ObjectMapper objectMapper;

  public OrderController(OrderService orderService, ObjectMapper objectMapper) {
    this.orderService = orderService;
    this.objectMapper = objectMapper;
  }

  /** Creates an order from the raw JSON body; answers 201 with the saved order. */
  @PostMapping
  ResponseEntity<OrderResponse> create(@RequestBody(required = false) String body) {
    Order order = orderService.create(parseObject(body));
    return ResponseEntity.status(201).body(OrderResponse.from(order));
  }

  /** Returns one order by its id. */
  @GetMapping("/{orderId}")
  OrderResponse get(@PathVariable String orderId) {
    return OrderResponse.from(orderService.get(orderId));
  }

  /** Lists the orders of a customer, newest first. */
  @GetMapping
  List<OrderResponse> list(@RequestParam(name = "customerId", required = false) String customerId) {
    return orderService.listByCustomer(customerId).stream().map(OrderResponse::from).toList();
  }

  // The body is read raw so that "customerId": 1001 is not coerced into a valid string.
  private Map<String, Object> parseObject(String body) {
    if (body == null || body.isBlank()) {
      throw new ValidationException(NOT_AN_OBJECT);
    }
    JsonNode node;
    try {
      node = objectMapper.readTree(body);
    } catch (JsonProcessingException e) {
      throw new ValidationException(NOT_AN_OBJECT);
    }
    if (node == null || !node.isObject()) {
      throw new ValidationException(NOT_AN_OBJECT);
    }
    return objectMapper.convertValue(node, new TypeReference<Map<String, Object>>() {});
  }
}
