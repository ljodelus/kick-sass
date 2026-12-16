// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.Objects;
import java.util.UUID;

/**
 * Identifier of an organization (a tenant). Part of the execution context: every module may
 * reference it.
 *
 * @param value the UUID of the organization
 */
public record OrganizationId(UUID value) {

  /** Rejects a missing value. */
  public OrganizationId {
    Objects.requireNonNull(value, "value");
  }
}
