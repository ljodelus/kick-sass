// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import java.util.Objects;
import java.util.UUID;

/**
 * Identifier of a note: the only type of this aggregate that another aggregate may import.
 *
 * @param value the UUID of the note
 */
public record NoteId(UUID value) {

  /** Rejects a missing value. */
  public NoteId {
    Objects.requireNonNull(value, "value");
  }
}
