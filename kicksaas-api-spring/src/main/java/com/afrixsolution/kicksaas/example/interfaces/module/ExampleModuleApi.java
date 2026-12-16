// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.interfaces.module;

import com.afrixsolution.kicksaas.example.api.ExampleApi;
import com.afrixsolution.kicksaas.example.application.command.note.CreateNote;
import com.afrixsolution.kicksaas.example.application.command.note.CreateNoteCommand;
import com.afrixsolution.kicksaas.example.domain.model.note.InvalidNoteText;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteText;
import java.util.Objects;

/**
 * Implements {@link ExampleApi} on the use cases of the module: it translates the exchange types
 * into commands, and the domain exceptions into the exception the API declares, with the same code.
 */
public final class ExampleModuleApi implements ExampleApi {

  private final CreateNote createNote;

  /**
   * Creates the API.
   *
   * @param createNote the use case that creates a note
   */
  public ExampleModuleApi(CreateNote createNote) {
    this.createNote = Objects.requireNonNull(createNote, "createNote");
  }

  @Override
  public CreatedNote createNote(NewNote request) {
    NoteText text;
    try {
      text = new NoteText(request.text());
    } catch (InvalidNoteText e) {
      throw new InvalidNote(e.code(), String.valueOf(e.getMessage()), e);
    }
    var id = createNote.handle(new CreateNoteCommand(request.organizationId(), text));
    return new CreatedNote(id.value());
  }
}
