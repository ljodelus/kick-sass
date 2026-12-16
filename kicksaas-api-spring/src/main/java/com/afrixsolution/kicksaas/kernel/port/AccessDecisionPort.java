// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.port;

import com.afrixsolution.kicksaas.kernel.types.ModuleName;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import com.afrixsolution.kicksaas.kernel.types.UserAccountId;

/**
 * Decision on an action, taken by the request guard before the use case: may this account do this
 * action in this module? The decision on a given resource is taken later, in the use case.
 * Implemented by the authorization module.
 *
 * <p>Provisional signature: the decision will also carry the maximum scope of the action (read or
 * write) once the authorization module defines it.
 */
public interface AccessDecisionPort {

  /**
   * Decides whether an account may do an action in a module of an organization.
   *
   * @param account the authenticated account
   * @param organization the active organization
   * @param module the module that owns the action
   * @param action the name of the action, as declared by the module
   * @return {@code true} if the action is allowed
   */
  boolean mayDo(
      UserAccountId account, OrganizationId organization, ModuleName module, String action);
}
