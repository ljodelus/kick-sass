// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.api;

import com.afrixsolution.kicksaas.kernel.types.DomainException;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.Objects;
import java.util.UUID;

/**
 * API of the example module: what another module may ask it. It exchanges records, never an entity.
 */
public interface ExampleApi {

  /**
   * Creates a note.
   *
   * @param request what to create
   * @return the created note
   * @throws InvalidNote if the text is blank or too long
   */
  CreatedNote createNote(NewNote request);

  /**
   * The note asked for breaks a rule of the module; its {@link #code()} is the stable code of the
   * rule, which the API translates into a problem.
   */
  final class InvalidNote extends DomainException {

    private static final long serialVersionUID = 1L;

    /** Stable code: the text is blank or too long. */
    public static final String INVALID_NOTE_TEXT = "invalid_note_text";

    /**
     * Creates the exception.
     *
     * @param code stable code of the broken rule
     * @param message explanation for developers; it never carries the text itself
     * @param cause the domain exception translated
     */
    public InvalidNote(String code, String message, Throwable cause) {
      super(code, message, cause);
    }
  }

  /**
   * A note to create.
   *
   * @param organizationId the organization that will own it
   * @param text its text: not blank, at most 500 characters
   */
  record NewNote(OrganizationId organizationId, String text) {

    /** Rejects missing values. */
    public NewNote {
      Objects.requireNonNull(organizationId, "organizationId");
      Objects.requireNonNull(text, "text");
    }

    @Override
    public String toString() {
      return "NewNote[organizationId=" + organizationId + ", text=***]";
    }
  }

  /**
   * A created note.
   *
   * @param noteId its identifier
   */
  record CreatedNote(UUID noteId) {

    /** Rejects a missing value. */
    public CreatedNote {
      Objects.requireNonNull(noteId, "noteId");
    }
  }
}
