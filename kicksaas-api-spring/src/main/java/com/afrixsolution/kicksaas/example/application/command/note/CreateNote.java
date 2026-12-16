// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.application.command.note;

import com.afrixsolution.kicksaas.example.domain.model.note.NoteId;

/** Input port: creates a note. */
public interface CreateNote {

  /**
   * Creates a note and publishes its creation.
   *
   * @param command what to create
   * @return the identifier of the new note
   */
  NoteId handle(CreateNoteCommand command);
}
