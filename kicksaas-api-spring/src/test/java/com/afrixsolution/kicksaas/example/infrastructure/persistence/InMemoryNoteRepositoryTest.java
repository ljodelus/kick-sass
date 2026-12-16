// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.infrastructure.persistence;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.afrixsolution.kicksaas.example.domain.model.note.Note;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteId;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteText;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class InMemoryNoteRepositoryTest {

  private static final UUID NOTE = UUID.fromString("0193c7a0-0000-7000-8000-000000000001");
  private static final OrganizationId ORGANIZATION = new OrganizationId(UUID.randomUUID());

  private final InMemoryNoteRepository notes = new InMemoryNoteRepository();

  @Test
  void finds_a_saved_note() {
    var note = Note.create(() -> NOTE, ORGANIZATION, new NoteText("First"));
    notes.add(note);

    assertThat(notes.findById(new NoteId(NOTE))).containsSame(note);
  }

  @Test
  void refuses_an_identifier_already_saved() {
    notes.add(Note.create(() -> NOTE, ORGANIZATION, new NoteText("First")));
    var second = Note.create(() -> NOTE, ORGANIZATION, new NoteText("Second"));

    assertThatThrownBy(() -> notes.add(second))
        .isInstanceOf(IllegalStateException.class)
        .hasMessageContaining("already saved");
  }

  @Test
  void finds_nothing_for_an_unknown_identifier() {
    assertThat(notes.findById(new NoteId(UUID.randomUUID()))).isEmpty();
  }
}
