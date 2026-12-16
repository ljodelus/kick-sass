# SPDX-License-Identifier: Apache-2.0
"""Events of the example module kept in memory: they are not part of the contract."""

from threading import Lock
from typing import final

from kicksaas.modules.example.domain.model.note import NoteEvent

__all__ = ["InMemoryExampleIntegrationEvents"]


@final
class InMemoryExampleIntegrationEvents:
    """Keeps the published events, in order."""

    def __init__(self) -> None:
        """Starts empty."""
        self._published: list[NoteEvent] = []
        self._lock = Lock()

    def publish(self, events: list[NoteEvent]) -> None:
        """Keeps the events."""
        with self._lock:
            self._published.extend(events)

    def published(self) -> list[NoteEvent]:
        """Returns a copy of the events published so far."""
        with self._lock:
            return list(self._published)
