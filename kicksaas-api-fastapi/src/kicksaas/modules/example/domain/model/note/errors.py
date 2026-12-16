# SPDX-License-Identifier: Apache-2.0
"""Business errors of the Note aggregate."""

from typing import Final, final

from kicksaas.kernel.types import DomainError

__all__ = ["InvalidNoteTextError", "NoteError"]


class NoteError(DomainError):
    """Base of the errors of the Note aggregate."""


@final
class InvalidNoteTextError(NoteError):
    """The text of a note is blank or too long."""

    CODE: Final = "invalid_note_text"

    def __init__(self, message: str) -> None:
        """Creates the error; the message never carries the text itself."""
        super().__init__(self.CODE, message)
