// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import com.afrixsolution.kicksaas.kernel.types.DomainException;

/** Rules of the Note aggregate that a request broke. */
public abstract sealed class NoteException extends DomainException permits InvalidNoteText {

  private static final long serialVersionUID = 1L;

  NoteException(String code, String message) {
    super(code, message);
  }
}
