# SPDX-License-Identifier: Apache-2.0
from uuid import UUID, uuid4

import pytest

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.api import NewNote
from kicksaas.modules.example.application.commands.note import CreateNoteCommand, CreateNoteHandler
from kicksaas.modules.example.domain.model.note import Note, NoteCreated, NoteId, NoteText
from kicksaas.modules.example.infrastructure.messaging.in_memory_example_integration_events import (
    InMemoryExampleIntegrationEvents,
)
from kicksaas.modules.example.infrastructure.persistence.in_memory_note_repository import (
    InMemoryNoteRepository,
)
from kicksaas.modules.example.interfaces.module.example_module_api import ExampleModuleApi

NOTE = UUID("0193c7a0-0000-7000-8000-000000000001")
ORGANIZATION = OrganizationId(UUID("0193c7a0-0000-7000-8000-0000000000aa"))


class FixedIds:
    def next(self) -> UUID:
        return NOTE


@pytest.fixture
def notes() -> InMemoryNoteRepository:
    return InMemoryNoteRepository()


@pytest.fixture
def events() -> InMemoryExampleIntegrationEvents:
    return InMemoryExampleIntegrationEvents()


@pytest.fixture
def handler(
    notes: InMemoryNoteRepository, events: InMemoryExampleIntegrationEvents
) -> CreateNoteHandler:
    return CreateNoteHandler(notes, events, FixedIds())


def test_saves_the_new_note(handler: CreateNoteHandler, notes: InMemoryNoteRepository) -> None:
    note_id = handler.handle(CreateNoteCommand(ORGANIZATION, NoteText("Call back")))

    saved = notes.find_by_id(note_id)
    assert note_id == NoteId(NOTE)
    assert saved is not None
    assert saved.text.value == "Call back"


def test_publishes_the_creation(
    handler: CreateNoteHandler, events: InMemoryExampleIntegrationEvents
) -> None:
    handler.handle(CreateNoteCommand(ORGANIZATION, NoteText("Call back")))

    assert events.published() == [NoteCreated(NoteId(NOTE), ORGANIZATION)]


def test_repository_refuses_an_identifier_already_saved(notes: InMemoryNoteRepository) -> None:
    notes.add(Note.create(FixedIds(), ORGANIZATION, NoteText("First")))

    with pytest.raises(RuntimeError, match="already saved"):
        notes.add(Note.create(FixedIds(), ORGANIZATION, NoteText("Second")))


def test_repository_finds_nothing_for_an_unknown_identifier(notes: InMemoryNoteRepository) -> None:
    assert notes.find_by_id(NoteId(uuid4())) is None


def test_module_api_creates_a_note_and_returns_its_identifier(handler: CreateNoteHandler) -> None:
    created = ExampleModuleApi(handler).create_note(NewNote(ORGANIZATION, "Call back"))

    assert created.note_id == NOTE


def test_module_api_refuses_a_blank_text_with_the_error_the_api_declares(
    handler: CreateNoteHandler,
) -> None:
    with pytest.raises(ValueError, match="blank"):
        ExampleModuleApi(handler).create_note(NewNote(ORGANIZATION, " "))


def test_module_api_masks_the_text_of_a_request() -> None:
    assert "Personal" not in repr(NewNote(ORGANIZATION, "Personal detail"))
