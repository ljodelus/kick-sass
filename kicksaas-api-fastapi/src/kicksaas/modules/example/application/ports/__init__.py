# SPDX-License-Identifier: Apache-2.0
"""Ports of the example module's application layer, implemented by its infrastructure."""

from typing import Protocol

from kicksaas.modules.example.domain.model.note import NoteEvent

__all__ = ["ExampleIntegrationEvents"]


class ExampleIntegrationEvents(Protocol):
    """Publishes the events of the example module, in the transaction of the change."""

    def publish(self, events: list[NoteEvent]) -> None:
        """Publishes events."""
        ...
