# SPDX-License-Identifier: Apache-2.0
"""Pure types that every layer may use, the domain included.

Identifiers of the execution context, module names, domain events and errors, identifier generator.
"""

import re
from dataclasses import dataclass
from typing import Protocol, final
from uuid import UUID

__all__ = ["AccountId", "DomainError", "DomainEvent", "IdGenerator", "ModuleName", "OrganizationId"]

_MODULE_NAME = re.compile(r"[a-z][a-z0-9_]{0,62}")


@final
@dataclass(frozen=True, slots=True)
class OrganizationId:
    """Identifier of an organization (a tenant), part of the execution context."""

    value: UUID


@final
@dataclass(frozen=True, slots=True)
class AccountId:
    """Identifier of a user account, part of the execution context."""

    value: UUID


@final
@dataclass(frozen=True, slots=True)
class ModuleName:
    """Name of a module, as declared in contracts/modules.yaml (for example ``crm``).

    Each module declares its own name; the core never lists the modules.
    """

    value: str

    def __post_init__(self) -> None:
        """Rejects a value that is not a module name."""
        if not _MODULE_NAME.fullmatch(self.value):
            msg = f"Not a module name: {self.value!r}"
            raise ValueError(msg)


class DomainEvent:
    """A fact that happened in an aggregate, named in the past tense.

    Each aggregate declares a closed union of its events, all subclasses of this one.
    """

    __slots__ = ()


class DomainError(Exception):
    """Base of the business errors: a broken rule of the domain, with a stable code.

    The API translates the code into a problem (RFC 9457). Each aggregate declares its own subclass.
    """

    def __init__(self, code: str, message: str) -> None:
        """Creates the error.

        Args:
            code: stable code of the broken rule, in snake case (for example ``invalid_note_text``).
            message: explanation for developers; it never carries personal data.
        """
        super().__init__(message)
        self.code = code


class IdGenerator(Protocol):
    """Generates the identifiers of new aggregates: time-ordered UUID version 7.

    Injected into the factories of the domain, so that tests can fix the identifiers.
    """

    def next(self) -> UUID:
        """Returns a new identifier."""
        ...
