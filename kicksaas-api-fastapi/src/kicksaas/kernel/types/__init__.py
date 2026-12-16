# SPDX-License-Identifier: Apache-2.0
"""Pure types that every layer may use, the domain included.

Identifiers of the execution context, module names, domain events and errors, identifier generator.
"""

import re
from dataclasses import dataclass
from typing import Protocol, final
from uuid import UUID

__all__ = [
    "WHITE_SPACE",
    "DomainError",
    "DomainEvent",
    "IdGenerator",
    "ModuleName",
    "OrganizationId",
    "UserAccountId",
    "strip_white_space",
]

_MODULE_NAME = re.compile(r"[a-z][a-z0-9_]{0,62}")

WHITE_SPACE = (
    "\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007"
    "\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)
"""The 25 characters of the Unicode property ``White_Space``, the same set in both backends.

``str.strip()`` without argument also removes U+001C to U+001F, and the Java ``String.strip()``
keeps the no-break spaces: neither is used for a rule of the domain.
"""


def strip_white_space(text: str) -> str:
    """Removes the leading and trailing white space of a text, as `WHITE_SPACE` defines it."""
    return text.strip(WHITE_SPACE)


@final
@dataclass(frozen=True, slots=True)
class OrganizationId:
    """Identifier of an organization (a tenant), part of the execution context."""

    value: UUID


@final
@dataclass(frozen=True, slots=True)
class UserAccountId:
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
