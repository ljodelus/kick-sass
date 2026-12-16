# SPDX-License-Identifier: Apache-2.0
"""Domain events of the Note aggregate."""

from dataclasses import dataclass
from typing import final

from kicksaas.kernel.types import DomainEvent, OrganizationId
from kicksaas.modules.example.domain.model.note.values import NoteId

__all__ = ["NoteCreated", "NoteEvent"]


@final
@dataclass(frozen=True, slots=True)
class NoteCreated(DomainEvent):
    """A note was created."""

    note_id: NoteId
    organization_id: OrganizationId


type NoteEvent = NoteCreated
"""Closed union of the events of the Note aggregate."""
