// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import com.afrixsolution.kicksaas.kernel.id.UuidV7Generator;
import com.afrixsolution.kicksaas.kernel.port.AccessDecisionPort;
import com.afrixsolution.kicksaas.kernel.port.ActorContextPort;
import com.afrixsolution.kicksaas.kernel.port.MaintenancePort;
import com.afrixsolution.kicksaas.kernel.port.ModuleActivationPort;
import com.afrixsolution.kicksaas.kernel.port.QuotaPolicyPort;
import com.afrixsolution.kicksaas.kernel.types.IdGenerator;
import java.security.SecureRandom;
import java.time.Clock;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Binds the ports of the core to their implementations.
 *
 * <p>The modules that implement the ports do not exist yet. Until they do, each port is bound to a
 * provisional implementation that refuses every call: a mechanism that used one by mistake would
 * fail closed, never let a request through. Each binding names the module that replaces it.
 */
@Configuration(proxyBeanMethods = false)
public class KernelConfiguration {

  /** Clock of the backend, in UTC. */
  @Bean
  Clock clock() {
    return Clock.systemUTC();
  }

  /** Generator of the identifiers of new aggregates. */
  @Bean
  IdGenerator idGenerator(Clock clock) {
    return new UuidV7Generator(clock, new SecureRandom());
  }

  /** Provisional: replaced by the identity and organizations modules. */
  @Bean
  ActorContextPort actorContextPort() {
    return (account, organization) -> {
      throw notWired("ActorContextPort", "identity and organizations");
    };
  }

  /** Provisional: replaced by the authorization module. */
  @Bean
  AccessDecisionPort accessDecisionPort() {
    return (account, organization, module, action) -> {
      throw notWired("AccessDecisionPort", "authorization");
    };
  }

  /** Provisional: replaced by the subscriptions module. */
  @Bean
  ModuleActivationPort moduleActivationPort() {
    return (organization, module) -> {
      throw notWired("ModuleActivationPort", "subscriptions");
    };
  }

  /** Provisional: replaced by the subscriptions module. */
  @Bean
  QuotaPolicyPort quotaPolicyPort() {
    return (organization, quota) -> {
      throw notWired("QuotaPolicyPort", "subscriptions");
    };
  }

  /** Provisional: replaced by the platform module. */
  @Bean
  MaintenancePort maintenancePort() {
    return () -> {
      throw notWired("MaintenancePort", "platform");
    };
  }

  /** Error of a provisional port: names the port and the module that will implement it. */
  static UnsupportedOperationException notWired(String port, String modules) {
    return new UnsupportedOperationException(
        port + " is not implemented yet: the " + modules + " module(s) will implement it");
  }
}
