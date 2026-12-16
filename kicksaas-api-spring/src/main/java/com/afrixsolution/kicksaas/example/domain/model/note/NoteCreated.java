// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.Objects;

/**
 * A note was created. Carries identifiers only: the text stays in the aggregate.
 *
 * @param noteId the new note
 * @param organizationId the organization that owns it
 */
public record NoteCreated(NoteId noteId, OrganizationId organizationId) implements NoteEvent {

  /** Rejects missing values. */
  public NoteCreated {
    Objects.requireNonNull(noteId, "noteId");
    Objects.requireNonNull(organizationId, "organizationId");
  }
}
