# SPDX-License-Identifier: Apache-2.0
"""Published API of the example module: the only part other modules may import.

Its types are its own: no type of the domain or of the generated code crosses it.
"""

from dataclasses import dataclass, field
from typing import Protocol, final
from uuid import UUID

from kicksaas.kernel.types import OrganizationId

__all__ = ["CreatedNote", "ExampleApi", "NewNote"]


@final
@dataclass(frozen=True, slots=True)
class NewNote:
    """A note to create; its text is masked in the representation."""

    organization_id: OrganizationId
    text: str = field(repr=False)


@final
@dataclass(frozen=True, slots=True)
class CreatedNote:
    """The note created."""

    note_id: UUID


class ExampleApi(Protocol):
    """What other modules may ask of the example module."""

    def create_note(self, note: NewNote) -> CreatedNote:
        """Creates a note.

        Raises:
            ValueError: the text is blank or too long.
        """
        ...
