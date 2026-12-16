# SPDX-License-Identifier: Apache-2.0
from uuid import UUID, uuid4

import pytest

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.domain.model.note import Note, NoteText
from kicksaas.modules.example.domain.model.note.ids import NoteId
from kicksaas.modules.example.infrastructure.persistence.in_memory_note_repository import (
    InMemoryNoteRepository,
)

NOTE = UUID("0193c7a0-0000-7000-8000-000000000001")
ORGANIZATION = OrganizationId(uuid4())


class FixedIds:
    def next(self) -> UUID:
        return NOTE


def test_finds_a_saved_note() -> None:
    notes = InMemoryNoteRepository()
    note = Note.create(FixedIds(), ORGANIZATION, NoteText("First"))
    notes.add(note)

    assert notes.find_by_id(NoteId(NOTE)) is note


def test_refuses_an_identifier_already_saved() -> None:
    notes = InMemoryNoteRepository()
    notes.add(Note.create(FixedIds(), ORGANIZATION, NoteText("First")))

    with pytest.raises(RuntimeError, match="already saved"):
        notes.add(Note.create(FixedIds(), ORGANIZATION, NoteText("Second")))


def test_finds_nothing_for_an_unknown_identifier() -> None:
    assert InMemoryNoteRepository().find_by_id(NoteId(uuid4())) is None
