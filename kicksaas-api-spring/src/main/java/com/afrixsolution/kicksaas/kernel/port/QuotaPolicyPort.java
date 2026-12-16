// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.port;

import com.afrixsolution.kicksaas.kernel.types.OrganizationId;

/**
 * Limits of the plan of an organization. Implemented by the subscriptions module; used by the quota
 * and rate mechanism.
 */
public interface QuotaPolicyPort {

  /**
   * Returns the limit of a quota for an organization.
   *
   * @param organization the organization
   * @param quota the name of the quota, as declared in the plans
   * @return the limit; never negative
   */
  long limitOf(OrganizationId organization, String quota);
}
