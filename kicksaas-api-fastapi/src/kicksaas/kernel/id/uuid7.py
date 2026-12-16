# SPDX-License-Identifier: Apache-2.0
"""UUID version 7 generator of the core."""

import uuid
from typing import final

__all__ = ["UuidV7Generator"]


@final
class UuidV7Generator:
    """Generates UUID version 7 (RFC 9562, section 5.7) with the standard ``uuid.uuid7()``.

    48 bits of Unix time in milliseconds, a counter, then random bits: identifiers sort by creation
    time, also within one millisecond.

    Known difference with the Spring backend: there, the clock is injected and the bits after the
    time are all random, so identifiers of the same millisecond are not ordered among themselves.
    Here, the clock is the system clock read by the standard library. Both are valid UUID version 7.
    """

    def next(self) -> uuid.UUID:
        """Returns a new identifier."""
        return uuid.uuid7()
