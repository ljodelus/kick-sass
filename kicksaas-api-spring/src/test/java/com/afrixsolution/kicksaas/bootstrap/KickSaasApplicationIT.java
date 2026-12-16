// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.hamcrest.Matchers.containsString;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.afrixsolution.kicksaas.example.api.ExampleApi;
import com.afrixsolution.kicksaas.generated.http.model.Problem;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.net.URI;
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
        .andExpect(content().string(containsString("https://id.test/realms/")))
        .andExpect(
            content()
                .string(org.hamcrest.Matchers.not(containsString("https://auth.example.com"))));
  }

  @Test
  void redirects_docs_to_swagger_ui() throws Exception {
    mvc.perform(get("/docs"))
        .andExpect(status().is3xxRedirection())
        .andExpect(header().string("Location", "/swagger-ui/index.html"));
  }

  /**
   * The parameters of Swagger UI, the same in both backends: the FastAPI backend checks the same
   * list on its own page.
   */
  @Test
  void configures_swagger_ui_as_the_fastapi_backend() throws Exception {
    mvc.perform(get("/v3/api-docs/swagger-config"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.url").value("/openapi.yaml"))
        .andExpect(jsonPath("$.validatorUrl").value(""));
    mvc.perform(get("/swagger-ui/swagger-initializer.js"))
        .andExpect(status().isOk())
        .andExpect(content().string(containsString("dom_id: '#swagger-ui'")))
        .andExpect(content().string(containsString("deepLinking: true")))
        .andExpect(content().string(containsString("SwaggerUIBundle.presets.apis")))
        .andExpect(content().string(containsString("SwaggerUIStandalonePreset")))
        .andExpect(content().string(containsString("SwaggerUIBundle.plugins.DownloadUrl")))
        .andExpect(content().string(containsString("layout: \"StandaloneLayout\"")));
    mvc.perform(get("/swagger-ui/index.html"))
        .andExpect(status().isOk())
        .andExpect(content().string(containsString("<title>Swagger UI</title>")));
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "/v3/api-docs",
        "/v3/api-docs.yaml",
        "/v3/api-docs/default",
        "/v3/api-%64ocs",
        "/v3/api-docs;x=1"
      })
  void publishes_no_specification_of_its_own(String path) throws Exception {
    mvc.perform(get(URI.create(path))).andExpect(status().isNotFound());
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
