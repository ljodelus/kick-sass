# SPDX-License-Identifier: Apache-2.0
"""The Note aggregate root."""

from typing import final

from kicksaas.kernel.types import IdGenerator, OrganizationId
from kicksaas.modules.example.domain.model.note.events import NoteCreated, NoteEvent
from kicksaas.modules.example.domain.model.note.ids import NoteId
from kicksaas.modules.example.domain.model.note.values import NoteText

__all__ = ["Note"]


@final
class Note:
    """A short text kept by an organization.

    Created by `Note.create`, which records `NoteCreated`; loaded by `Note.reconstitute`, which
    records nothing. Two notes are equal when they have the same identifier.
    """

    __slots__ = ("_events", "_id", "_organization_id", "_text", "_version")

    def __init__(
        self,
        note_id: NoteId,
        organization_id: OrganizationId,
        text: NoteText,
        version: int | None,
    ) -> None:
        """Builds the aggregate; use `create` or `reconstitute`."""
        self._id = note_id
        self._organization_id = organization_id
        self._text = text
        self._version = version
        self._events: list[NoteEvent] = []

    @classmethod
    def create(cls, ids: IdGenerator, organization_id: OrganizationId, text: NoteText) -> Note:
        """Creates a note and records its creation.

        Args:
            ids: generator of the new identifier.
            organization_id: the organization that keeps the note.
            text: the text of the note.

        Returns:
            The new note, not yet saved (no version).
        """
        note = cls(NoteId(ids.next()), organization_id, text, None)
        note._events.append(NoteCreated(note._id, organization_id))
        return note

    @classmethod
    def reconstitute(
        cls, note_id: NoteId, organization_id: OrganizationId, text: NoteText, version: int
    ) -> Note:
        """Rebuilds a saved note, without recording any event."""
        return cls(note_id, organization_id, text, version)

    def pull_events(self) -> list[NoteEvent]:
        """Returns the events recorded since the last call, and forgets them."""
        events, self._events = self._events, []
        return events

    @property
    def id(self) -> NoteId:
        """The identifier of the note."""
        return self._id

    @property
    def organization_id(self) -> OrganizationId:
        """The organization that keeps the note."""
        return self._organization_id

    @property
    def text(self) -> NoteText:
        """The text of the note."""
        return self._text

    @property
    def version(self) -> int | None:
        """The version of the saved note, for optimistic locking; ``None`` before the first save."""
        return self._version

    def __eq__(self, other: object) -> bool:
        """Compares the identifiers."""
        return isinstance(other, Note) and other._id == self._id

    def __hash__(self) -> int:
        """Hashes the identifier."""
        return hash(self._id)
