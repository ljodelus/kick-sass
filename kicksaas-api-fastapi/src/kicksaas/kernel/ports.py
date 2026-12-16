# SPDX-License-Identifier: Apache-2.0
"""Ports of the core: facts the core mechanisms need from the modules.

The modules implement them; the composition root binds each one to its implementation.
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, final

from kicksaas.kernel.types import ModuleName, OrganizationId, UserAccountId

__all__ = [
    "AccessDecisionPort",
    "ActorContext",
    "ActorContextPort",
    "MaintenancePort",
    "MaintenanceState",
    "ModuleActivationPort",
    "OrganizationStatus",
    "QuotaPolicyPort",
]


class OrganizationStatus(StrEnum):
    """Status of an organization, as the guard reads it."""

    ACTIVE = "active"
    """Normal use."""
    SUSPENDED = "suspended"
    """Suspended: read only, portal and public pages closed."""
    DELETING = "deleting"
    """Being deleted: every request is refused."""


@final
@dataclass(frozen=True, slots=True)
class ActorContext:
    """Facts about an account in an organization.

    Attributes:
        account_active: whether the account may sign in.
        member: whether the account is a member of the organization.
        multi_factor_required: whether the organization requires a second factor.
        organization_status: the status of the organization.
    """

    account_active: bool
    member: bool
    multi_factor_required: bool
    organization_status: OrganizationStatus


class ActorContextPort(Protocol):
    """Facts about the caller that the request guard checks first.

    Implemented by the identity and organizations modules, from their published views; used by the
    request guard and the real-time gateway.
    """

    def describe(self, account: UserAccountId, organization: OrganizationId) -> ActorContext:
        """Describes an account in an organization.

        Args:
            account: the authenticated account.
            organization: the active organization.

        Returns:
            The facts the guard checks about this account in this organization.
        """
        ...


class AccessDecisionPort(Protocol):
    """Decision on an action, taken by the request guard before the use case.

    May this account do this action in this module? The decision on a given resource is taken
    later, in the use case. Implemented by the authorization module.

    Provisional signature: the decision will also carry the maximum scope of the action (read or
    write) once the authorization module defines it.
    """

    def may_do(
        self, account: UserAccountId, organization: OrganizationId, module: ModuleName, action: str
    ) -> bool:
        """Decides whether an account may do an action in a module of an organization.

        Args:
            account: the authenticated account.
            organization: the active organization.
            module: the module that owns the action.
            action: the name of the action, as declared by the module.

        Returns:
            ``True`` if the action is allowed.
        """
        ...


class ModuleActivationPort(Protocol):
    """Whether a module is included in the plan of an organization.

    Implemented by the subscriptions module; used by the request guard.
    """

    def is_active(self, organization: OrganizationId, module: ModuleName) -> bool:
        """Tells whether a module is active for an organization.

        Args:
            organization: the organization.
            module: the module.

        Returns:
            ``True`` if the plan of the organization includes the module.
        """
        ...


class QuotaPolicyPort(Protocol):
    """Limits of the plan of an organization.

    Implemented by the subscriptions module; used by the quota and rate mechanism.
    """

    def limit_of(self, organization: OrganizationId, quota: str) -> int:
        """Returns the limit of a quota for an organization.

        Args:
            organization: the organization.
            quota: the name of the quota, as declared by the module that counts it.

        Returns:
            The limit, never negative.
        """
        ...


class MaintenanceState(StrEnum):
    """Maintenance state of the instance."""

    NONE = "none"
    """No maintenance."""
    READ_ONLY = "read_only"
    """Maintenance in read-only mode: writes are refused."""
    UNAVAILABLE = "unavailable"
    """Announced unavailability: every request is refused, except the console."""


class MaintenancePort(Protocol):
    """Maintenance state of the instance.

    Implemented by the platform module; used by the request guard and the job queue.
    """

    def current(self) -> MaintenanceState:
        """Returns the current maintenance state of the instance.

        Returns:
            The state, read at each call.
        """
        ...
