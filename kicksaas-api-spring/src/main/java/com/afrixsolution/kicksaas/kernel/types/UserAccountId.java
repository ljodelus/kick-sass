// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.Objects;
import java.util.UUID;

/**
 * Identifier of a user account. Part of the execution context: every module may reference it.
 *
 * @param value the UUID of the account
 */
public record UserAccountId(UUID value) {

  /** Rejects a missing value. */
  public UserAccountId {
    Objects.requireNonNull(value, "value");
  }
}
