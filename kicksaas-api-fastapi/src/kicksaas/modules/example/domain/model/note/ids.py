# SPDX-License-Identifier: Apache-2.0
"""Identifier of the Note aggregate, alone in its module.

It is the only type another aggregate may import: import ``note.ids``, never the ``note`` package.
"""

from dataclasses import dataclass
from typing import final
from uuid import UUID

__all__ = ["NoteId"]


@final
@dataclass(frozen=True, slots=True)
class NoteId:
    """Identifier of a note."""

    value: UUID
