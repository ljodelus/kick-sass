// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.json;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.afrixsolution.kicksaas.generated.http.model.Money;
import com.afrixsolution.kicksaas.generated.http.model.Period;
import com.afrixsolution.kicksaas.generated.http.model.Problem;
import java.time.OffsetDateTime;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.DatabindException;
import tools.jackson.databind.json.JsonMapper;

class JsonRulesTest {

  private static final String PROBLEM =
      """
      {"type": "about:blank", "title": "Bad request", "status": 400, "code": "invalid",
       "correlation_id": "c-1" %s}\
      """;

  private final JsonMapper mapper = JsonRules.apply(JsonMapper.builder()).build();

  @Test
  void reads_an_absent_optional_property_as_null() {
    var problem = mapper.readValue(PROBLEM.formatted(""), Problem.class);

    assertThat(problem.errors()).isNull();
  }

  @Test
  void refuses_an_explicit_null_on_a_property_marked_null_rejected() {
    assertThatThrownBy(
            () -> mapper.readValue(PROBLEM.formatted(", \"errors\": null"), Problem.class))
        .isInstanceOf(DatabindException.class)
        .hasMessageContaining("errors");
  }

  @Test
  void refuses_an_explicit_null_in_a_nested_record() {
    var json = PROBLEM.formatted(", \"errors\": [{\"pointer\": null, \"code\": \"required\"}]");

    assertThatThrownBy(() -> mapper.readValue(json, Problem.class))
        .isInstanceOf(DatabindException.class)
        .hasMessageContaining("pointer");
  }

  @Test
  void accepts_an_explicit_null_on_a_nullable_property() {
    var problem = mapper.readValue(PROBLEM.formatted(", \"detail\": null"), Problem.class);

    assertThat(problem.detail()).isNull();
  }

  @Test
  void refuses_an_unknown_property() {
    assertThatThrownBy(() -> mapper.readValue(PROBLEM.formatted(", \"extra\": 1"), Problem.class))
        .isInstanceOf(DatabindException.class);
  }

  @Test
  void refuses_a_number_where_the_contract_expects_a_string() {
    assertThatThrownBy(
            () -> mapper.readValue("{\"amount\": 12.5, \"currency\": \"EUR\"}", Money.class))
        .isInstanceOf(DatabindException.class);
  }

  @Test
  void refuses_a_string_where_the_contract_expects_an_integer() {
    assertThatThrownBy(
            () -> mapper.readValue(PROBLEM.replace("400", "\"400\"").formatted(""), Problem.class))
        .isInstanceOf(DatabindException.class);
  }

  @ParameterizedTest
  @ValueSource(strings = {"20261216", "[2026, 12, 16]", "[]", "{}", "true"})
  void reads_a_date_only_from_a_string(String value) {
    var json = "{\"start\": " + value + ", \"end\": \"2026-12-31\"}";

    assertThatThrownBy(() -> mapper.readValue(json, Period.class))
        .isInstanceOf(DatabindException.class);
  }

  @ParameterizedTest
  @ValueSource(
      strings = {"1765900800", "1765900800.5", "[2026, 12, 16, 18, 0]", "[]", "{}", "false"})
  void reads_a_date_time_only_from_a_string(String value) {
    assertThatThrownBy(() -> mapper.readValue("{\"at\": " + value + "}", Stamped.class))
        .isInstanceOf(DatabindException.class);
  }

  @Test
  void reads_an_iso_8601_date_time() {
    var stamped = mapper.readValue("{\"at\": \"2026-12-16T18:00:00Z\"}", Stamped.class);

    assertThat(stamped.at()).isEqualTo(OffsetDateTime.parse("2026-12-16T18:00:00Z"));
  }

  /** A record with a date-time, as the contract's Instant. */
  record Stamped(OffsetDateTime at) {}
}
