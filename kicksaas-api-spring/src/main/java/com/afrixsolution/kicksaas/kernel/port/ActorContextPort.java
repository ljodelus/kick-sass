// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.port;

import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import com.afrixsolution.kicksaas.kernel.types.UserAccountId;

/**
 * Facts about the caller that the request guard checks first: the status of the account, its
 * membership of the active organization, the authentication policy of that organization, and the
 * status of the organization. Implemented by the identity and organizations modules, from their
 * published views; used by the request guard and the real-time gateway.
 */
public interface ActorContextPort {

  /**
   * Describes an account in an organization.
   *
   * @param account the authenticated account
   * @param organization the organization named by the request
   * @return the facts the guard checks
   */
  ActorContext describe(UserAccountId account, OrganizationId organization);

  /**
   * Facts about an account in an organization.
   *
   * @param accountActive whether the account may sign in
   * @param member whether the account is a member of the organization
   * @param multiFactorRequired whether the organization requires a second factor
   * @param organizationStatus the status of the organization
   */
  record ActorContext(
      boolean accountActive,
      boolean member,
      boolean multiFactorRequired,
      OrganizationStatus organizationStatus) {}

  /** Status of an organization, as the guard reads it. */
  enum OrganizationStatus {
    /** Normal use. */
    ACTIVE,
    /** Suspended: read only, portal and public pages closed. */
    SUSPENDED,
    /** Being deleted: every request is refused. */
    DELETING
  }
}
