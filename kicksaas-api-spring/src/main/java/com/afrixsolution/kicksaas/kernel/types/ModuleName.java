// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.Objects;
import java.util.regex.Pattern;

/**
 * Name of a module, as declared in contracts/modules.yaml (for example {@code crm}). Each module
 * declares its own name; the core never lists the modules.
 *
 * @param value lower-case letters, digits and underscores, starting with a letter
 */
public record ModuleName(String value) {

  private static final Pattern FORMAT = Pattern.compile("[a-z][a-z0-9_]{0,62}");

  /** Rejects a value that is not a module name. */
  public ModuleName {
    Objects.requireNonNull(value, "value");
    if (!FORMAT.matcher(value).matches()) {
      throw new IllegalArgumentException("Not a module name: " + value);
    }
  }
}
