# SPDX-License-Identifier: Apache-2.0
"""Aggregate Note: a short text an organization keeps. It exists to show the layers of a module.

Its identifier is not exported here: import it from `ids`, the only module another aggregate may
import.
"""

from kicksaas.modules.example.domain.model.note.errors import InvalidNoteTextError, NoteError
from kicksaas.modules.example.domain.model.note.events import NoteCreated, NoteEvent
from kicksaas.modules.example.domain.model.note.note import Note
from kicksaas.modules.example.domain.model.note.repository import NoteRepository
from kicksaas.modules.example.domain.model.note.values import NoteText

__all__ = [
    "InvalidNoteTextError",
    "Note",
    "NoteCreated",
    "NoteError",
    "NoteEvent",
    "NoteRepository",
    "NoteText",
]
