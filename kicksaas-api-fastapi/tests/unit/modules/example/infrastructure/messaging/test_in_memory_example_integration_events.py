# SPDX-License-Identifier: Apache-2.0
from uuid import uuid4

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.domain.model.note import NoteCreated
from kicksaas.modules.example.domain.model.note.ids import NoteId
from kicksaas.modules.example.infrastructure.messaging.in_memory_example_integration_events import (
    InMemoryExampleIntegrationEvents,
)


def test_keeps_the_published_events_in_order() -> None:
    events = InMemoryExampleIntegrationEvents()
    first = NoteCreated(NoteId(uuid4()), OrganizationId(uuid4()))
    second = NoteCreated(NoteId(uuid4()), OrganizationId(uuid4()))

    events.publish([first])
    events.publish([second])

    assert events.published() == [first, second]


def test_returns_a_copy_of_the_published_events() -> None:
    events = InMemoryExampleIntegrationEvents()
    events.published().append(NoteCreated(NoteId(uuid4()), OrganizationId(uuid4())))

    assert events.published() == []
