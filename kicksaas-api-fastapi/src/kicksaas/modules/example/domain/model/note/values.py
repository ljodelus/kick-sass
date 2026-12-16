# SPDX-License-Identifier: Apache-2.0
"""Value objects of the Note aggregate (its identifier is in `ids`)."""

from dataclasses import dataclass, field
from typing import ClassVar, final

from kicksaas.kernel.types import strip_white_space
from kicksaas.modules.example.domain.model.note.errors import InvalidNoteTextError

__all__ = ["NoteText"]


@final
@dataclass(frozen=True, slots=True)
class NoteText:
    """Text of a note: trimmed, not blank, at most `MAX_LENGTH` characters (code points).

    Trimmed of the Unicode white space (`kicksaas.kernel.types.WHITE_SPACE`), as in the Spring
    backend.

    The text may hold personal data: its representation masks it.
    """

    MAX_LENGTH: ClassVar[int] = 500

    value: str = field(repr=False)

    def __post_init__(self) -> None:
        """Trims the text, then checks its rules."""
        trimmed = strip_white_space(self.value)
        if not trimmed:
            msg = "The text of a note must not be blank"
            raise InvalidNoteTextError(msg)
        if len(trimmed) > self.MAX_LENGTH:
            msg = f"The text of a note has at most {self.MAX_LENGTH} characters"
            raise InvalidNoteTextError(msg)
        object.__setattr__(self, "value", trimmed)

    def __repr__(self) -> str:
        """Masks the text."""
        return "NoteText(***)"
