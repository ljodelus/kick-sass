// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import java.util.Optional;

/** Collection of the notes: one repository for the root of the aggregate. */
public interface NoteRepository {

  /**
   * Adds a new note.
   *
   * @param note a note never saved
   * @throws IllegalStateException if a note with the same identifier exists
   */
  void add(Note note);

  /**
   * Finds a note.
   *
   * @param id its identifier
   * @return the note, or empty if there is none
   */
  Optional<Note> findById(NoteId id);
}
