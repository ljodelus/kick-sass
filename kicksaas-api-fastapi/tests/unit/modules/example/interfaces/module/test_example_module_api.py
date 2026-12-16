# SPDX-License-Identifier: Apache-2.0
from uuid import UUID, uuid4

import pytest

from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.api import InvalidNoteError, NewNote
from kicksaas.modules.example.application.commands.note import CreateNoteHandler
from kicksaas.modules.example.domain.model.note import InvalidNoteTextError
from kicksaas.modules.example.infrastructure.messaging.in_memory_example_integration_events import (
    InMemoryExampleIntegrationEvents,
)
from kicksaas.modules.example.infrastructure.persistence.in_memory_note_repository import (
    InMemoryNoteRepository,
)
from kicksaas.modules.example.interfaces.module.example_module_api import ExampleModuleApi

NOTE = UUID("0193c7a0-0000-7000-8000-000000000001")
ORGANIZATION = OrganizationId(uuid4())


class FixedIds:
    def next(self) -> UUID:
        return NOTE


@pytest.fixture
def api() -> ExampleModuleApi:
    handler = CreateNoteHandler(
        InMemoryNoteRepository(), InMemoryExampleIntegrationEvents(), FixedIds()
    )
    return ExampleModuleApi(handler)


def test_creates_a_note_and_returns_its_identifier(api: ExampleModuleApi) -> None:
    assert api.create_note(NewNote(ORGANIZATION, "Call back")).note_id == NOTE


def test_refuses_a_blank_text_with_the_error_the_api_declares_and_its_stable_code(
    api: ExampleModuleApi,
) -> None:
    with pytest.raises(InvalidNoteError, match="blank") as raised:
        api.create_note(NewNote(ORGANIZATION, " "))

    assert raised.value.code == InvalidNoteError.INVALID_NOTE_TEXT
    assert isinstance(raised.value.__cause__, InvalidNoteTextError)


def test_masks_the_text_of_a_request() -> None:
    assert "Personal" not in repr(NewNote(ORGANIZATION, "Personal detail"))
