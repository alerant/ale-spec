package org.example.tariffchange.order.domain;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.stream.Stream;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

@Tag("unit")
class OrderRulesTest {

  static Stream<Arguments> wrongCustomerIds() {
    String format = "customerId must be C- followed by 4 digits";
    return Stream.of(
        Arguments.of(null, "customerId is required"),
        Arguments.of(1001, "customerId must be a string"),
        Arguments.of("c-1001", format),
        Arguments.of("X-1001", format),
        Arguments.of("C-100", format),
        Arguments.of("C-10012", format),
        Arguments.of("C-10A1", format));
  }

  static Stream<Arguments> wrongPhoneNumbers() {
    String format = "phoneNumber must be 9 digits";
    return Stream.of(
        Arguments.of(null, "phoneNumber is required"),
        Arguments.of(999000001, "phoneNumber must be a string"),
        Arguments.of("99900000", format),
        Arguments.of("9990000011", format),
        Arguments.of("99900000A", format));
  }

  static Stream<Arguments> wrongTariffs() {
    String format = "targetTariff must be one of SMALL, MEDIUM, LARGE";
    return Stream.of(
        Arguments.of(null, "targetTariff is required"),
        Arguments.of(7, "targetTariff must be a string"),
        Arguments.of("HUGE", format),
        Arguments.of("large", format),
        Arguments.of(" LARGE", format));
  }

  @ParameterizedTest
  @MethodSource("wrongCustomerIds")
  @DisplayName(
      "M1-1-02 customerId that is missing, null, not a string or badly formatted is refused")
  void m1_1_02_customerIdRefused(Object value, String detail) {
    assertThatThrownBy(() -> OrderRules.customerId(value))
        .isInstanceOf(ValidationException.class)
        .hasMessage(detail);
  }

  @ParameterizedTest
  @ValueSource(strings = {"C-1001"})
  @DisplayName("M1-1-02 customerId C-1001 is accepted")
  void m1_1_02_customerIdAccepted(String value) {
    assertThat(OrderRules.customerId(value)).isEqualTo("C-1001");
  }

  @ParameterizedTest
  @MethodSource("wrongPhoneNumbers")
  @DisplayName(
      "M1-1-02 phoneNumber that is missing, not a string, too short, too long or with a non-digit"
          + " is refused")
  void m1_1_02_phoneNumberRefused(Object value, String detail) {
    assertThatThrownBy(() -> OrderRules.phoneNumber(value))
        .isInstanceOf(ValidationException.class)
        .hasMessage(detail);
  }

  @ParameterizedTest
  @ValueSource(strings = {"999000001"})
  @DisplayName("M1-1-02 phoneNumber 999000001 is accepted")
  void m1_1_02_phoneNumberAccepted(String value) {
    assertThat(OrderRules.phoneNumber(value)).isEqualTo("999000001");
  }

  @ParameterizedTest
  @MethodSource("wrongTariffs")
  @DisplayName(
      "M1-1-02 targetTariff that is missing, not a string, unknown, in a wrong case or with a space"
          + " is refused")
  void m1_1_02_targetTariffRefused(Object value, String detail) {
    assertThatThrownBy(() -> OrderRules.targetTariff(value))
        .isInstanceOf(ValidationException.class)
        .hasMessage(detail);
  }

  @ParameterizedTest
  @ValueSource(strings = {"SMALL", "MEDIUM", "LARGE"})
  @DisplayName("M1-1-02 targetTariff SMALL, MEDIUM and LARGE are accepted")
  void m1_1_02_targetTariffAccepted(String value) {
    assertThat(OrderRules.targetTariff(value)).isEqualTo(value);
  }
}
