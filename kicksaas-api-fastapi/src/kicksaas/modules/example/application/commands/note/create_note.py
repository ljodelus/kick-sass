# SPDX-License-Identifier: Apache-2.0
"""Use case: create a note."""

from dataclasses import dataclass
from typing import Protocol, final

from kicksaas.kernel.types import IdGenerator, OrganizationId
from kicksaas.modules.example.application.ports import ExampleIntegrationEvents
from kicksaas.modules.example.domain.model.note import Note, NoteRepository, NoteText
from kicksaas.modules.example.domain.model.note.ids import NoteId

__all__ = ["CreateNote", "CreateNoteCommand", "CreateNoteHandler"]


@final
@dataclass(frozen=True, slots=True)
class CreateNoteCommand:
    """Request to create a note."""

    organization_id: OrganizationId
    text: NoteText


class CreateNote(Protocol):
    """Creates a note."""

    def handle(self, command: CreateNoteCommand) -> NoteId:
        """Creates the note.

        Args:
            command: the organization and the text of the note.

        Returns:
            The identifier of the new note.
        """
        ...


@final
class CreateNoteHandler:
    """Creates a note, saves it and publishes its events.

    The transaction around the save and the publication comes with the persistence of the core,
    in a later change: the adapters of this module are in memory.
    """

    def __init__(
        self, notes: NoteRepository, events: ExampleIntegrationEvents, ids: IdGenerator
    ) -> None:
        """Receives the repository, the publisher of events and the identifier generator."""
        self._notes = notes
        self._events = events
        self._ids = ids

    def handle(self, command: CreateNoteCommand) -> NoteId:
        """Creates the note and returns its identifier."""
        note = Note.create(self._ids, command.organization_id, command.text)
        self._notes.add(note)
        self._events.publish(note.pull_events())
        return note.id
