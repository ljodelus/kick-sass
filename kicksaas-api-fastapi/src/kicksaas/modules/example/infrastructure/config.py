# SPDX-License-Identifier: Apache-2.0
"""Wiring of the example module, called once by the composition root."""

from kicksaas.kernel.types import IdGenerator
from kicksaas.modules.example.api import ExampleApi
from kicksaas.modules.example.application.commands.note import CreateNoteHandler
from kicksaas.modules.example.infrastructure.messaging.in_memory_example_integration_events import (
    InMemoryExampleIntegrationEvents,
)
from kicksaas.modules.example.infrastructure.persistence.in_memory_note_repository import (
    InMemoryNoteRepository,
)
from kicksaas.modules.example.interfaces.module.example_module_api import ExampleModuleApi

__all__ = ["register_example"]


def register_example(ids: IdGenerator) -> ExampleApi:
    """Builds the adapters and the use cases of the module, and returns its API."""
    handler = CreateNoteHandler(InMemoryNoteRepository(), InMemoryExampleIntegrationEvents(), ids)
    return ExampleModuleApi(handler)
