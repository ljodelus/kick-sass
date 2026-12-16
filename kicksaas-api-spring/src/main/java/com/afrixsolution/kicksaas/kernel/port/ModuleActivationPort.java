// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.port;

import com.afrixsolution.kicksaas.kernel.types.ModuleName;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;

/**
 * Whether a module is included in the plan of an organization. Implemented by the subscriptions
 * module; used by the request guard.
 */
public interface ModuleActivationPort {

  /**
   * Tells whether a module is active for an organization.
   *
   * @param organization the active organization
   * @param module the module the request targets
   * @return {@code true} if the plan of the organization includes the module
   */
  boolean isActive(OrganizationId organization, ModuleName module);
}
