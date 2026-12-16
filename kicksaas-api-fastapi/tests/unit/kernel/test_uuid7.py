# SPDX-License-Identifier: Apache-2.0
import time

from kicksaas.kernel.id.uuid7 import UuidV7Generator


def test_generates_version_7_with_the_rfc_variant() -> None:
    value = UuidV7Generator().next()

    assert value.version == 7
    assert value.variant == "specified in RFC 4122"


def test_starts_with_the_current_time_in_milliseconds() -> None:
    before = time.time_ns() // 1_000_000
    value = UuidV7Generator().next()
    after = time.time_ns() // 1_000_000

    assert before <= value.int >> 80 <= after


def test_generates_increasing_and_distinct_identifiers() -> None:
    generator = UuidV7Generator()
    values = [generator.next() for _ in range(1000)]

    assert values == sorted(values)
    assert len(set(values)) == len(values)
