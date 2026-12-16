// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class NoteTest {

  private static final UUID NOTE = UUID.fromString("0193c7a0-0000-7000-8000-000000000001");
  private static final OrganizationId ORGANIZATION =
      new OrganizationId(UUID.fromString("0193c7a0-0000-7000-8000-0000000000aa"));

  @Test
  void creates_a_note_and_records_its_creation() {
    var note = Note.create(() -> NOTE, ORGANIZATION, new NoteText("Call back on Monday"));

    assertThat(note.id()).isEqualTo(new NoteId(NOTE));
    assertThat(note.organizationId()).isEqualTo(ORGANIZATION);
    assertThat(note.version()).isNull();
    assertThat(note.pullEvents()).containsExactly(new NoteCreated(new NoteId(NOTE), ORGANIZATION));
  }

  @Test
  void forgets_the_events_once_pulled() {
    var note = Note.create(() -> NOTE, ORGANIZATION, new NoteText("Call back on Monday"));
    note.pullEvents();

    assertThat(note.pullEvents()).isEmpty();
  }

  @Test
  void reconstitutes_a_saved_note_without_events() {
    var note = Note.reconstitute(new NoteId(NOTE), ORGANIZATION, new NoteText("Saved"), 3);

    assertThat(note.version()).isEqualTo(3L);
    assertThat(note.pullEvents()).isEmpty();
  }

  @Test
  void equals_another_note_with_the_same_identifier() {
    var created = Note.create(() -> NOTE, ORGANIZATION, new NoteText("First"));
    var loaded = Note.reconstitute(new NoteId(NOTE), ORGANIZATION, new NoteText("Second"), 1);

    assertThat(created).isEqualTo(loaded).hasSameHashCodeAs(loaded);
  }

  @Test
  void trims_the_text() {
    assertThat(new NoteText("  Call back  ").value()).isEqualTo("Call back");
  }

  @Test
  void rejects_a_blank_text() {
    assertThatThrownBy(() -> new NoteText("   "))
        .isInstanceOf(InvalidNoteText.class)
        .extracting("code")
        .isEqualTo(InvalidNoteText.CODE);
  }

  @Test
  void rejects_a_text_longer_than_the_limit() {
    var text = "a".repeat(NoteText.MAX_LENGTH + 1);

    assertThatThrownBy(() -> new NoteText(text))
        .isInstanceOf(InvalidNoteText.class)
        .hasMessage("The text of a note has at most 500 characters");
  }

  @Test
  void counts_the_length_in_code_points() {
    var atLimit = "\uD83D\uDE00".repeat(NoteText.MAX_LENGTH);

    assertThat(new NoteText(atLimit).value()).isEqualTo(atLimit);
    assertThatThrownBy(() -> new NoteText(atLimit + "\uD83D\uDE00"))
        .isInstanceOf(InvalidNoteText.class);
  }

  @Test
  void rejects_a_text_of_no_break_spaces() {
    assertThatThrownBy(() -> new NoteText("\u00A0\u202F\u00A0"))
        .isInstanceOf(InvalidNoteText.class)
        .hasMessage("The text of a note must not be blank");
  }

  @Test
  void masks_the_text_in_its_description() {
    assertThat(new NoteText("Personal detail")).hasToString("NoteText[***]");
  }
}
