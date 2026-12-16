# SPDX-License-Identifier: Apache-2.0
"""What the composition root builds at startup, kept in the lifespan state of the application."""

from dataclasses import dataclass
from typing import final

from kicksaas.kernel.ports import (
    AccessDecisionPort,
    ActorContextPort,
    MaintenancePort,
    ModuleActivationPort,
    QuotaPolicyPort,
)
from kicksaas.kernel.types import IdGenerator
from kicksaas.modules.example.api import ExampleApi

__all__ = ["Container"]


@final
@dataclass(frozen=True, slots=True)
class Container:
    """Adapters, ports and module APIs, built once in the lifespan of the application."""

    ids: IdGenerator
    actor_context: ActorContextPort
    access_decision: AccessDecisionPort
    module_activation: ModuleActivationPort
    quota_policy: QuotaPolicyPort
    maintenance: MaintenancePort
    example: ExampleApi
