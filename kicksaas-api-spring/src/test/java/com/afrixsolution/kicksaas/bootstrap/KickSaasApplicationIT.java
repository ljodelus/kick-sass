// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.afrixsolution.kicksaas.example.api.ExampleApi;
import com.afrixsolution.kicksaas.generated.http.model.Problem;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import tools.jackson.databind.DatabindException;
import tools.jackson.databind.json.JsonMapper;

@SpringBootTest(properties = "kicksaas.api-docs.identity-provider-url=https://id.test")
@AutoConfigureMockMvc
class KickSaasApplicationIT {

  @Autowired private MockMvc mvc;
  @Autowired private JsonMapper mapper;
  @Autowired private ExampleApi exampleApi;

  @Test
  void serves_the_contract_with_the_configured_identity_provider() throws Exception {
    mvc.perform(get("/openapi.yaml"))
        .andExpect(status().isOk())
        .andExpect(
            content().string(org.hamcrest.Matchers.containsString("https://id.test/realms/")))
        .andExpect(
            content()
                .string(
                    org.hamcrest.Matchers.not(
                        org.hamcrest.Matchers.containsString("https://auth.example.com"))));
  }

  @Test
  void serves_swagger_ui_on_the_contract() throws Exception {
    mvc.perform(get("/docs")).andExpect(status().is3xxRedirection());
    mvc.perform(get("/v3/api-docs/swagger-config"))
        .andExpect(status().isOk())
        .andExpect(content().string(org.hamcrest.Matchers.containsString("/openapi.yaml")));
  }

  @ParameterizedTest
  @ValueSource(strings = {"/v3/api-docs", "/v3/api-docs.yaml", "/v3/api-docs/default"})
  void publishes_no_specification_of_its_own(String path) throws Exception {
    mvc.perform(get(path)).andExpect(status().isNotFound());
  }

  @Test
  void applies_the_request_rules_to_the_json_mapper_of_spring() {
    var json =
        """
        {"type": "about:blank", "title": "t", "status": 400, "code": "c",
         "correlation_id": "x", "errors": null}\
        """;

    assertThatThrownBy(() -> mapper.readValue(json, Problem.class))
        .isInstanceOf(DatabindException.class);
  }

  @Test
  void wires_the_example_module() {
    var created =
        exampleApi.createNote(new ExampleApi.NewNote(new OrganizationId(UUID.randomUUID()), "Hi"));

    assertThat(created.noteId().version()).isEqualTo(7);
  }
}
