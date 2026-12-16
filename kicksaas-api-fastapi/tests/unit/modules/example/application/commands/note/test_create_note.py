# SPDX-License-Identifier: Apache-2.0
from uuid import UUID

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.application.commands.note import CreateNoteCommand, CreateNoteHandler
from kicksaas.modules.example.domain.model.note import NoteCreated, NoteText
from kicksaas.modules.example.domain.model.note.ids import NoteId
from kicksaas.modules.example.infrastructure.messaging.in_memory_example_integration_events import (
    InMemoryExampleIntegrationEvents,
)
from kicksaas.modules.example.infrastructure.persistence.in_memory_note_repository import (
    InMemoryNoteRepository,
)

NOTE = UUID("0193c7a0-0000-7000-8000-000000000001")
ORGANIZATION = OrganizationId(UUID("0193c7a0-0000-7000-8000-0000000000aa"))


class FixedIds:
    def next(self) -> UUID:
        return NOTE


def test_saves_the_new_note() -> None:
    notes = InMemoryNoteRepository()
    handler = CreateNoteHandler(notes, InMemoryExampleIntegrationEvents(), FixedIds())

    note_id = handler.handle(CreateNoteCommand(ORGANIZATION, NoteText("Call back")))

    saved = notes.find_by_id(note_id)
    assert note_id == NoteId(NOTE)
    assert saved is not None
    assert saved.text.value == "Call back"


def test_publishes_the_creation() -> None:
    events = InMemoryExampleIntegrationEvents()
    handler = CreateNoteHandler(InMemoryNoteRepository(), events, FixedIds())

    handler.handle(CreateNoteCommand(ORGANIZATION, NoteText("Call back")))

    assert events.published() == [NoteCreated(NoteId(NOTE), ORGANIZATION)]
