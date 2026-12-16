// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.json;

import org.springframework.boot.jackson.autoconfigure.JsonMapperBuilderCustomizer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Applies {@link JsonRules} to the JSON mapper of Spring MVC. Imported by the composition root. */
@Configuration(proxyBeanMethods = false)
public class JsonConfiguration {

  /** Customizer that applies the rules of the requests. */
  @Bean
  JsonMapperBuilderCustomizer requestRules() {
    return JsonRules::apply;
  }
}
