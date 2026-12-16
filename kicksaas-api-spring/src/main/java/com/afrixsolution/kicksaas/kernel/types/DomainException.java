// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.Objects;

/**
 * Base of the business exceptions: a broken rule of the domain, identified by a stable code that
 * the API translates into a problem (RFC 9457). Each aggregate declares a sealed subclass.
 */
public abstract class DomainException extends RuntimeException {

  private static final long serialVersionUID = 1L;

  private final String code;

  /**
   * Creates the exception.
   *
   * @param code stable code of the broken rule, in snake case (for example {@code empty_note})
   * @param message explanation for developers; it never carries personal data
   */
  protected DomainException(String code, String message) {
    super(message);
    this.code = Objects.requireNonNull(code, "code");
  }

  /**
   * Creates the exception from another one, for example when a module API translates a domain
   * exception into the one it declares.
   *
   * @param code stable code of the broken rule, in snake case
   * @param message explanation for developers; it never carries personal data
   * @param cause the exception translated
   */
  protected DomainException(String code, String message, Throwable cause) {
    super(message, cause);
    this.code = Objects.requireNonNull(code, "code");
  }

  /** Returns the stable code of the broken rule. */
  public String code() {
    return code;
  }
}
