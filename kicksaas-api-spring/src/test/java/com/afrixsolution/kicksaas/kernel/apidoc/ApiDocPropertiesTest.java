// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.net.URI;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class ApiDocPropertiesTest {

  @ParameterizedTest
  @ValueSource(
      strings = {
        "ftp://id.example.org",
        "id.example.org",
        "https://id.example.org/",
        "https:id.example.org",
        "https:///realms"
      })
  void refuses_an_identity_provider_url_that_is_not_a_base_http_url(String url) {
    assertThatThrownBy(() -> new ApiDocProperties(true, URI.create(url)))
        .isInstanceOf(IllegalArgumentException.class);
  }
}
