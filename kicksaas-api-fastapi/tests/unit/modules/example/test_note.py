# SPDX-License-Identifier: Apache-2.0
from uuid import UUID

import pytest

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.domain.model.note import (
    InvalidNoteTextError,
    Note,
    NoteCreated,
    NoteId,
    NoteText,
)

NOTE = UUID("0193c7a0-0000-7000-8000-000000000001")
ORGANIZATION = OrganizationId(UUID("0193c7a0-0000-7000-8000-0000000000aa"))


class FixedIds:
    def next(self) -> UUID:
        return NOTE


def test_creates_a_note_and_records_its_creation() -> None:
    note = Note.create(FixedIds(), ORGANIZATION, NoteText("Call back on Monday"))

    assert note.id == NoteId(NOTE)
    assert note.organization_id == ORGANIZATION
    assert note.text.value == "Call back on Monday"
    assert note.version is None
    assert note.pull_events() == [NoteCreated(NoteId(NOTE), ORGANIZATION)]


def test_forgets_the_events_once_pulled() -> None:
    note = Note.create(FixedIds(), ORGANIZATION, NoteText("Call back on Monday"))
    note.pull_events()

    assert note.pull_events() == []


def test_reconstitutes_a_saved_note_without_events() -> None:
    note = Note.reconstitute(NoteId(NOTE), ORGANIZATION, NoteText("Saved"), 3)

    assert note.version == 3
    assert note.pull_events() == []


def test_equals_another_note_with_the_same_identifier() -> None:
    created = Note.create(FixedIds(), ORGANIZATION, NoteText("First"))
    loaded = Note.reconstitute(NoteId(NOTE), ORGANIZATION, NoteText("Second"), 1)

    assert created == loaded
    assert hash(created) == hash(loaded)
    assert created != object()


def test_trims_the_text() -> None:
    assert NoteText("  Call back  ").value == "Call back"


def test_rejects_a_blank_text() -> None:
    with pytest.raises(InvalidNoteTextError) as raised:
        NoteText("   ")

    assert raised.value.code == InvalidNoteTextError.CODE


def test_rejects_a_text_longer_than_the_limit() -> None:
    with pytest.raises(InvalidNoteTextError):
        NoteText("a" * (NoteText.MAX_LENGTH + 1))


def test_accepts_a_text_at_the_limit_counted_in_characters() -> None:
    assert len(NoteText("é" * NoteText.MAX_LENGTH).value) == NoteText.MAX_LENGTH


def test_masks_the_text_in_its_representation() -> None:
    assert repr(NoteText("Personal detail")) == "NoteText(***)"
