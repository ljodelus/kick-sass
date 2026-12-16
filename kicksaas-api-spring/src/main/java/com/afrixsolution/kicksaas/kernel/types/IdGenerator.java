// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.UUID;

/**
 * Generates the identifiers of new aggregates: time-ordered UUID version 7. Injected into the
 * factories of the domain, so that tests can fix the identifiers.
 */
public interface IdGenerator {

  /** Returns a new identifier. */
  UUID next();
}
