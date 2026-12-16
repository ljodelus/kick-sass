# SPDX-License-Identifier: Apache-2.0
"""Implementation of the example module's API."""

from typing import final

from kicksaas.modules.example.api import CreatedNote, InvalidNoteError, NewNote
from kicksaas.modules.example.application.commands.note import CreateNote, CreateNoteCommand
from kicksaas.modules.example.domain.model.note import InvalidNoteTextError, NoteText

__all__ = ["ExampleModuleApi"]


@final
class ExampleModuleApi:
    """Translates the published API into the use cases of the module."""

    def __init__(self, create_note: CreateNote) -> None:
        """Receives the use cases."""
        self._create_note = create_note

    def create_note(self, note: NewNote) -> CreatedNote:
        """Creates a note; a broken rule becomes the `InvalidNoteError` the API declares."""
        try:
            text = NoteText(note.text)
        except InvalidNoteTextError as error:
            raise InvalidNoteError(error.code, str(error)) from error
        note_id = self._create_note.handle(CreateNoteCommand(note.organization_id, text))
        return CreatedNote(note_id.value)
