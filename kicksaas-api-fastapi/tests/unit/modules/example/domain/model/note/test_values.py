# SPDX-License-Identifier: Apache-2.0
import pytest

from kicksaas.modules.example.domain.model.note import InvalidNoteTextError, NoteText


def test_trims_the_text() -> None:
    assert NoteText("  Call back  ").value == "Call back"


def test_rejects_a_blank_text() -> None:
    with pytest.raises(
        InvalidNoteTextError, match="^The text of a note must not be blank$"
    ) as raised:
        NoteText("   ")

    assert raised.value.code == InvalidNoteTextError.CODE


def test_rejects_a_text_of_no_break_spaces() -> None:
    with pytest.raises(InvalidNoteTextError, match="must not be blank"):
        NoteText("\u00a0\u202f\u00a0")


def test_keeps_a_character_that_unicode_does_not_call_white_space() -> None:
    assert NoteText("\u001cnote").value == "\u001cnote"


def test_rejects_a_text_longer_than_the_limit() -> None:
    with pytest.raises(
        InvalidNoteTextError, match="^The text of a note has at most 500 characters$"
    ):
        NoteText("a" * (NoteText.MAX_LENGTH + 1))


def test_counts_the_length_in_code_points() -> None:
    at_limit = "\U0001f600" * NoteText.MAX_LENGTH

    assert NoteText(at_limit).value == at_limit
    with pytest.raises(InvalidNoteTextError):
        NoteText(at_limit + "\U0001f600")


def test_masks_the_text_in_its_representation() -> None:
    assert repr(NoteText("Personal detail")) == "NoteText(***)"
