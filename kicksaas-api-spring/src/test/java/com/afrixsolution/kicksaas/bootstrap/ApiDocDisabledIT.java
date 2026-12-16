// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;

/** With the documentation disabled, the backend starts without the identity provider URL. */
@SpringBootTest(properties = "kicksaas.api-docs.enabled=false")
@AutoConfigureMockMvc
class ApiDocDisabledIT {

  @Autowired private MockMvc mvc;

  @ParameterizedTest
  @ValueSource(
      strings = {"/openapi.yaml", "/docs", "/swagger-ui/index.html", "/v3/api-docs/swagger-config"})
  void serves_no_documentation(String path) throws Exception {
    mvc.perform(get(path)).andExpect(status().isNotFound());
  }
}
