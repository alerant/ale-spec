package org.example.tariffchange.order.domain;

import java.util.Set;
import java.util.regex.Pattern;

/** The input rules of M1-R1: exact comparison, no trimming and no case folding. */
public final class OrderRules {

  private static final Pattern CUSTOMER_ID = Pattern.compile("C-[0-9]{4}");
  private static final Pattern PHONE_NUMBER = Pattern.compile("[0-9]{9}");
  private static final Set<String> TARIFFS = Set.of("SMALL", "MEDIUM", "LARGE");

  private OrderRules() {}

  /** Validates the customerId: required, C- followed by exactly 4 digits. */
  public static String customerId(Object value) {
    String text = requireString("customerId", value);
    if (!CUSTOMER_ID.matcher(text).matches()) {
      throw new ValidationException("customerId must be C- followed by 4 digits");
    }
    return text;
  }

  /** Validates the phoneNumber: required, exactly 9 digits. */
  public static String phoneNumber(Object value) {
    String text = requireString("phoneNumber", value);
    if (!PHONE_NUMBER.matcher(text).matches()) {
      throw new ValidationException("phoneNumber must be 9 digits");
    }
    return text;
  }

  /** Validates the targetTariff: required, one of SMALL, MEDIUM, LARGE. */
  public static String targetTariff(Object value) {
    String text = requireString("targetTariff", value);
    if (!TARIFFS.contains(text)) {
      throw new ValidationException("targetTariff must be one of SMALL, MEDIUM, LARGE");
    }
    return text;
  }

  // A missing value and a JSON null are both "required"; any non-string JSON value is refused.
  private static String requireString(String field, Object value) {
    if (value == null) {
      throw new ValidationException(field + " is required");
    }
    if (!(value instanceof String text)) {
      throw new ValidationException(field + " must be a string");
    }
    return text;
  }
}
