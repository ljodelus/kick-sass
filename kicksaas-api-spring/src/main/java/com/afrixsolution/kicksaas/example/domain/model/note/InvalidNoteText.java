// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

/** The text of a note is blank or too long. */
public final class InvalidNoteText extends NoteException {

  private static final long serialVersionUID = 1L;

  /** Stable code of the rule. */
  public static final String CODE = "invalid_note_text";

  InvalidNoteText(String message) {
    super(CODE, message);
  }
}
