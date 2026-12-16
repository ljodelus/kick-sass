// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.application.command.note;

import com.afrixsolution.kicksaas.example.domain.model.note.NoteText;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.Objects;

/**
 * Command to create a note.
 *
 * @param organizationId the organization that will own the note
 * @param text the text, already validated
 */
public record CreateNoteCommand(OrganizationId organizationId, NoteText text) {

  /** Rejects missing values. */
  public CreateNoteCommand {
    Objects.requireNonNull(organizationId, "organizationId");
    Objects.requireNonNull(text, "text");
  }
}
