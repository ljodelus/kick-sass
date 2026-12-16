// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import com.afrixsolution.kicksaas.kernel.types.IdGenerator;
import com.afrixsolution.kicksaas.kernel.types.OrganizationId;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import org.jspecify.annotations.Nullable;

/**
 * A short text kept by an organization: the aggregate of the reference module. Invariants: it
 * belongs to exactly one organization; its text is valid ({@link NoteText}). Create it with {@link
 * #create}; repositories load it with {@link #reconstitute}.
 */
public final class Note {

  private final NoteId id;
  private final OrganizationId organizationId;
  private final NoteText text;
  private final @Nullable Long version;
  private final List<NoteEvent> events = new ArrayList<>();

  private Note(NoteId id, OrganizationId organizationId, NoteText text, @Nullable Long version) {
    this.id = Objects.requireNonNull(id, "id");
    this.organizationId = Objects.requireNonNull(organizationId, "organizationId");
    this.text = Objects.requireNonNull(text, "text");
    this.version = version;
  }

  /**
   * Creates a note and records {@link NoteCreated}.
   *
   * @param ids generator of the new identifier
   * @param organizationId the organization that owns the note
   * @param text the text
   * @return the new note, not yet saved
   */
  public static Note create(IdGenerator ids, OrganizationId organizationId, NoteText text) {
    var note = new Note(new NoteId(ids.next()), organizationId, text, null);
    note.events.add(new NoteCreated(note.id, organizationId));
    return note;
  }

  /**
   * Rebuilds a saved note, without any event. For repositories only.
   *
   * @param id its identifier
   * @param organizationId its organization
   * @param text its text
   * @param version its version, for optimistic locking
   * @return the note
   */
  public static Note reconstitute(
      NoteId id, OrganizationId organizationId, NoteText text, long version) {
    return new Note(id, organizationId, text, version);
  }

  /** Returns the events recorded since the last call, and forgets them. */
  public List<NoteEvent> pullEvents() {
    var pulled = List.copyOf(events);
    events.clear();
    return pulled;
  }

  /** Returns the identifier. */
  public NoteId id() {
    return id;
  }

  /** Returns the organization that owns the note. */
  public OrganizationId organizationId() {
    return organizationId;
  }

  /** Returns the text. */
  public NoteText text() {
    return text;
  }

  /** Returns the version, or {@code null} for a note never saved. */
  public @Nullable Long version() {
    return version;
  }

  @Override
  public boolean equals(@Nullable Object other) {
    return other instanceof Note note && id.equals(note.id);
  }

  @Override
  public int hashCode() {
    return id.hashCode();
  }
}
