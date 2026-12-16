# SPDX-License-Identifier: Apache-2.0
"""Notes kept in memory: the example module has no table."""

from threading import Lock
from typing import final

from kicksaas.modules.example.domain.model.note import Note
from kicksaas.modules.example.domain.model.note.ids import NoteId

__all__ = ["InMemoryNoteRepository"]


@final
class InMemoryNoteRepository:
    """Keeps the notes in a dictionary, safely across threads."""

    def __init__(self) -> None:
        """Starts empty."""
        self._notes: dict[NoteId, Note] = {}
        self._lock = Lock()

    def add(self, note: Note) -> None:
        """Saves a new note; refuses an identifier already saved."""
        with self._lock:
            if note.id in self._notes:
                msg = "A note with this identifier is already saved"
                raise RuntimeError(msg)
            self._notes[note.id] = note

    def find_by_id(self, note_id: NoteId) -> Note | None:
        """Returns the note with this identifier, or ``None``."""
        with self._lock:
            return self._notes.get(note_id)
