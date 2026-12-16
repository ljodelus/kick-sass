// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.bootstrap;

import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.afrixsolution.kicksaas.kernel.types.ModuleName;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import com.afrixsolution.kicksaas.kernel.types.UserAccountId;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class KernelConfigurationTest {

  private static final UserAccountId ACCOUNT = new UserAccountId(UUID.randomUUID());
  private static final OrganizationId ORGANIZATION = new OrganizationId(UUID.randomUUID());
  private static final ModuleName CRM = new ModuleName("crm");

  private final KernelConfiguration configuration = new KernelConfiguration();

  @Test
  void provisional_actor_context_refuses_every_call() {
    assertThatThrownBy(() -> configuration.actorContextPort().describe(ACCOUNT, ORGANIZATION))
        .isInstanceOf(UnsupportedOperationException.class)
        .hasMessageContaining("ActorContextPort");
  }

  @Test
  void provisional_access_decision_refuses_every_call() {
    assertThatThrownBy(
            () -> configuration.accessDecisionPort().mayDo(ACCOUNT, ORGANIZATION, CRM, "read"))
        .isInstanceOf(UnsupportedOperationException.class)
        .hasMessageContaining("AccessDecisionPort");
  }

  @Test
  void provisional_module_activation_refuses_every_call() {
    assertThatThrownBy(() -> configuration.moduleActivationPort().isActive(ORGANIZATION, CRM))
        .isInstanceOf(UnsupportedOperationException.class)
        .hasMessageContaining("ModuleActivationPort");
  }

  @Test
  void provisional_quota_policy_refuses_every_call() {
    assertThatThrownBy(() -> configuration.quotaPolicyPort().limitOf(ORGANIZATION, "seats"))
        .isInstanceOf(UnsupportedOperationException.class)
        .hasMessageContaining("QuotaPolicyPort");
  }

  @Test
  void provisional_maintenance_refuses_every_call() {
    assertThatThrownBy(() -> configuration.maintenancePort().current())
        .isInstanceOf(UnsupportedOperationException.class)
        .hasMessageContaining("MaintenancePort");
  }
}
