// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.infrastructure.persistence;

import com.afrixsolution.kicksaas.example.domain.model.note.Note;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteId;
import com.afrixsolution.kicksaas.example.domain.model.note.NoteRepository;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Notes kept in memory: the reference module has no table. A real module translates its aggregate
 * to a persistence model here, under row-level security.
 */
public final class InMemoryNoteRepository implements NoteRepository {

  private final Map<NoteId, Note> notes = new ConcurrentHashMap<>();

  @Override
  public void add(Note note) {
    if (notes.putIfAbsent(note.id(), note) != null) {
      throw new IllegalStateException("A note with this identifier is already saved");
    }
  }

  @Override
  public Optional<Note> findById(NoteId id) {
    return Optional.ofNullable(notes.get(id));
  }
}
