# SPDX-License-Identifier: Apache-2.0
"""UUID version 7 generator of the core."""

import uuid
from typing import final

__all__ = ["UuidV7Generator"]


@final
class UuidV7Generator:
    """Generates UUID version 7 (RFC 9562, section 5.7) with the standard library.

    48 bits of Unix time in milliseconds, then random bits: identifiers sort by creation time.
    """

    def next(self) -> uuid.UUID:
        """Returns a new identifier."""
        return uuid.uuid7()
