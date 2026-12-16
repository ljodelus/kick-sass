// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class ModuleNameTest {

  @ParameterizedTest
  @ValueSource(strings = {"crm", "einvoicing", "example", "audit_log2"})
  void accepts_a_declared_module_name(String value) {
    assertThat(new ModuleName(value).value()).isEqualTo(value);
  }

  @ParameterizedTest
  @ValueSource(strings = {"", "Crm", "2crm", "crm-module", "crm;drop", "app_crm "})
  void refuses_a_value_that_is_not_a_module_name(String value) {
    assertThatThrownBy(() -> new ModuleName(value)).isInstanceOf(IllegalArgumentException.class);
  }
}
