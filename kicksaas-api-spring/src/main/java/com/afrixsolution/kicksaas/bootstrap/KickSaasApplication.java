// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import com.afrixsolution.kicksaas.example.infrastructure.config.ExampleConfiguration;
import com.afrixsolution.kicksaas.kernel.apidoc.ApiDocConfiguration;
import com.afrixsolution.kicksaas.kernel.json.JsonConfiguration;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.context.annotation.Import;

/**
 * Entry point of the Spring backend and its composition root. It scans nothing: the core and each
 * module are imported explicitly, one line per module.
 */
@SpringBootConfiguration(proxyBeanMethods = false)
@EnableAutoConfiguration
@Import({
  // Core
  JsonConfiguration.class,
  ApiDocConfiguration.class,
  KernelConfiguration.class,
  // Modules
  ExampleConfiguration.class,
})
public class KickSaasApplication {

  /**
   * Starts the backend.
   *
   * @param args command-line arguments, passed to Spring Boot
   */
  public static void main(String[] args) {
    SpringApplication.run(KickSaasApplication.class, args);
  }
}
