// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import org.springframework.boot.autoconfigure.condition.ConditionalOnBooleanProperty;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Serves the contract and Swagger UI when {@code kicksaas.api-docs.enabled} is true. Imported by
 * the composition root.
 */
@Configuration(proxyBeanMethods = false)
@EnableConfigurationProperties(ApiDocProperties.class)
@ConditionalOnBooleanProperty("kicksaas.api-docs.enabled")
public class ApiDocConfiguration {

  /** The contract, loaded once at startup: a missing file stops the startup. */
  @Bean
  ContractDocument contractDocument(ApiDocProperties properties) {
    return ContractDocument.load(properties.identityProviderUrl());
  }

  /** Hides the specification springdoc builds; Swagger UI shows the contract only. */
  @Bean
  GeneratedSpecificationFilter generatedSpecificationFilter() {
    return new GeneratedSpecificationFilter();
  }

  /** The controller of {@code /openapi.yaml}. */
  @Bean
  ContractController contractController(ContractDocument document) {
    return new ContractController(document);
  }
}
