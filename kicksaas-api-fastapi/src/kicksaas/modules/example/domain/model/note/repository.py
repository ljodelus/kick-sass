# SPDX-License-Identifier: Apache-2.0
"""Repository of the Note aggregate: a port of the domain, implemented by the infrastructure."""

from typing import Protocol

from kicksaas.modules.example.domain.model.note.note import Note
from kicksaas.modules.example.domain.model.note.values import NoteId

__all__ = ["NoteRepository"]


class NoteRepository(Protocol):
    """The collection of the notes."""

    def add(self, note: Note) -> None:
        """Saves a new note."""
        ...

    def find_by_id(self, note_id: NoteId) -> Note | None:
        """Returns the note with this identifier, or ``None``."""
        ...
