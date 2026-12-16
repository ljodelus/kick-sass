# SPDX-License-Identifier: Apache-2.0
"""Ports of the example module's application layer, implemented by its infrastructure."""

from typing import Protocol

from kicksaas.modules.example.domain.model.note import NoteEvent

__all__ = ["ExampleIntegrationEvents"]


class ExampleIntegrationEvents(Protocol):
    """Publishes the events of the example module.

    Once the core has its transactions, the events are published in the transaction of the change.
    """

    def publish(self, events: list[NoteEvent]) -> None:
        """Publishes events.

        Args:
            events: the events pulled from the aggregates, in the order they were recorded.
        """
        ...
