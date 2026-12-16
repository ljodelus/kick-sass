# SPDX-License-Identifier: Apache-2.0
"""Provisional implementations of the ports of the core.

The modules that implement the ports do not exist yet. Until they do, each port is bound to an
implementation that refuses every call: a mechanism that used one by mistake would fail closed,
never let a request through. Each one names the module that replaces it.
"""

from typing import NoReturn, final

from kicksaas.kernel.ports import ActorContext, MaintenanceState
from kicksaas.kernel.types import ModuleName, OrganizationId, UserAccountId

__all__ = [
    "NotWiredAccessDecision",
    "NotWiredActorContext",
    "NotWiredMaintenance",
    "NotWiredModuleActivation",
    "NotWiredQuotaPolicy",
    "PortNotWiredError",
]


class PortNotWiredError(NotImplementedError):
    """A port of the core was called before the module that implements it exists."""

    def __init__(self, port: str, modules: str) -> None:
        """Names the port and the module(s) that will implement it."""
        super().__init__(
            f"{port} is not implemented yet: the {modules} module(s) will implement it"
        )


def _refuse(port: str, modules: str) -> NoReturn:
    raise PortNotWiredError(port, modules)


@final
class NotWiredActorContext:
    """Provisional: replaced by the identity and organizations modules."""

    def describe(self, account: UserAccountId, organization: OrganizationId) -> ActorContext:  # noqa: ARG002
        """Refuses the call."""
        _refuse("ActorContextPort", "identity and organizations")


@final
class NotWiredAccessDecision:
    """Provisional: replaced by the authorization module."""

    def may_do(
        self,
        account: UserAccountId,  # noqa: ARG002
        organization: OrganizationId,  # noqa: ARG002
        module: ModuleName,  # noqa: ARG002
        action: str,  # noqa: ARG002
    ) -> bool:
        """Refuses the call."""
        _refuse("AccessDecisionPort", "authorization")


@final
class NotWiredModuleActivation:
    """Provisional: replaced by the subscriptions module."""

    def is_active(self, organization: OrganizationId, module: ModuleName) -> bool:  # noqa: ARG002
        """Refuses the call."""
        _refuse("ModuleActivationPort", "subscriptions")


@final
class NotWiredQuotaPolicy:
    """Provisional: replaced by the subscriptions module."""

    def limit_of(self, organization: OrganizationId, quota: str) -> int:  # noqa: ARG002
        """Refuses the call."""
        _refuse("QuotaPolicyPort", "subscriptions")


@final
class NotWiredMaintenance:
    """Provisional: replaced by the platform module."""

    def current(self) -> MaintenanceState:
        """Refuses the call."""
        _refuse("MaintenancePort", "platform")
