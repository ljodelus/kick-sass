// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.interfaces.module;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.afrixsolution.kicksaas.example.api.ExampleApi.InvalidNote;
import com.afrixsolution.kicksaas.example.api.ExampleApi.NewNote;
import com.afrixsolution.kicksaas.example.application.command.note.CreateNoteHandler;
import com.afrixsolution.kicksaas.example.domain.model.note.InvalidNoteText;
import com.afrixsolution.kicksaas.example.infrastructure.messaging.InMemoryExampleIntegrationEvents;
import com.afrixsolution.kicksaas.example.infrastructure.persistence.InMemoryNoteRepository;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class ExampleModuleApiTest {

  private static final UUID NOTE = UUID.fromString("0193c7a0-0000-7000-8000-000000000001");
  private static final OrganizationId ORGANIZATION = new OrganizationId(UUID.randomUUID());

  private final ExampleModuleApi api =
      new ExampleModuleApi(
          new CreateNoteHandler(
              new InMemoryNoteRepository(), new InMemoryExampleIntegrationEvents(), () -> NOTE));

  @Test
  void creates_a_note_and_returns_its_identifier() {
    assertThat(api.createNote(new NewNote(ORGANIZATION, "Call back")).noteId()).isEqualTo(NOTE);
  }

  @Test
  void refuses_a_blank_text_with_the_exception_the_api_declares_and_its_stable_code() {
    assertThatThrownBy(() -> api.createNote(new NewNote(ORGANIZATION, " ")))
        .isInstanceOfSatisfying(
            InvalidNote.class,
            e -> {
              assertThat(e.code()).isEqualTo(InvalidNote.INVALID_NOTE_TEXT);
              assertThat(e.getCause()).isInstanceOf(InvalidNoteText.class);
            });
  }

  @Test
  void masks_the_text_of_a_request_in_its_description() {
    assertThat(new NewNote(ORGANIZATION, "Personal detail").toString()).doesNotContain("Personal");
  }
}
