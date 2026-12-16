// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.application.command.note;

import static org.assertj.core.api.Assertions.assertThat;

import com.afrixsolution.kicksaas.example.domain.model.note.NoteCreated;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteId;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteText;
import com.afrixsolution.kicksaas.example.infrastructure.messaging.InMemoryExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.infrastructure.persistence.InMemoryNoteRepository;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class CreateNoteHandlerTest {

  private static final UUID NOTE = UUID.fromString("0193c7a0-0000-7000-8000-000000000001");
  private static final OrganizationId ORGANIZATION =
      new OrganizationId(UUID.fromString("0193c7a0-0000-7000-8000-0000000000aa"));

  private final InMemoryNoteRepository notes = new InMemoryNoteRepository();
  private final InMemoryExampleIntegrationEvents events = new InMemoryExampleIntegrationEvents();
  private final CreateNoteHandler handler = new CreateNoteHandler(notes, events, () -> NOTE);

  @Test
  void saves_the_new_note() {
    var id = handler.handle(new CreateNoteCommand(ORGANIZATION, new NoteText("Call back")));

    assertThat(id).isEqualTo(new NoteId(NOTE));
    assertThat(notes.findById(id))
        .hasValueSatisfying(note -> assertThat(note.text().value()).isEqualTo("Call back"));
  }

  @Test
  void publishes_the_creation() {
    handler.handle(new CreateNoteCommand(ORGANIZATION, new NoteText("Call back")));

    assertThat(events.published()).containsExactly(new NoteCreated(new NoteId(NOTE), ORGANIZATION));
  }
}
