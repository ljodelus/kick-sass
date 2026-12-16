// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.application.command.note;

import com.afrixsolution.kicksaas.example.application.port.ExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.domain.model.note.Note;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteId;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteRepository;
import com.afrixsolution.kicksaas.kernel.types.IdGenerator;
import java.util.Objects;

/**
 * Handles {@link CreateNoteCommand}: creates the note, adds it to the repository and publishes its
 * events. No business rule here: the aggregate holds them. The transaction manager of the core does
 * not exist yet; once it does, this handler runs its steps inside one transaction of the module.
 */
public final class CreateNoteHandler implements CreateNote {

  private final NoteRepository notes;
  private final ExampleIntegrationEvents integrationEvents;
  private final IdGenerator ids;

  /**
   * Creates the handler.
   *
   * @param notes the repository of notes
   * @param integrationEvents where the events of the module are published
   * @param ids generator of identifiers
   */
  public CreateNoteHandler(
      NoteRepository notes, ExampleIntegrationEvents integrationEvents, IdGenerator ids) {
    this.notes = Objects.requireNonNull(notes, "notes");
    this.integrationEvents = Objects.requireNonNull(integrationEvents, "integrationEvents");
    this.ids = Objects.requireNonNull(ids, "ids");
  }

  @Override
  public NoteId handle(CreateNoteCommand command) {
    var note = Note.create(ids, command.organizationId(), command.text());
    notes.add(note);
    integrationEvents.publish(note.pullEvents());
    return note.id();
  }
}
