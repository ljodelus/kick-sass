// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.id;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.security.SecureRandom;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class UuidV7GeneratorTest {

  private static final Instant NOW = Instant.parse("2026-12-16T18:00:00.123Z");

  @Test
  void generates_version_7_with_the_rfc_variant() {
    var id = generatorAt(NOW).next();

    assertThat(id.version()).isEqualTo(7);
    assertThat(id.variant()).isEqualTo(2);
  }

  @Test
  void puts_the_unix_time_in_milliseconds_in_the_first_48_bits() {
    var id = generatorAt(NOW).next();

    assertThat(id.getMostSignificantBits() >>> 16).isEqualTo(NOW.toEpochMilli());
  }

  @Test
  void sorts_identifiers_of_different_milliseconds_by_time() {
    var earlier = generatorAt(NOW).next();
    var later = generatorAt(NOW.plusMillis(1)).next();

    assertThat(earlier.toString()).isLessThan(later.toString());
  }

  @Test
  void generates_different_identifiers_in_the_same_millisecond() {
    var generator = generatorAt(NOW);

    assertThat(generator.next()).isNotEqualTo(generator.next());
  }

  @Test
  void keeps_only_the_random_bits_that_fit_beside_the_version_and_the_variant() {
    var allOnes =
        new SecureRandom() {
          private static final long serialVersionUID = 1L;

          @Override
          public long nextLong() {
            return -1L;
          }
        };
    var id = new UuidV7Generator(Clock.fixed(NOW, ZoneOffset.UTC), allOnes).next();

    assertThat(id.getMostSignificantBits()).isEqualTo((NOW.toEpochMilli() << 16) | 0x7FFFL);
    assertThat(id.getLeastSignificantBits()).isEqualTo(0xBFFF_FFFF_FFFF_FFFFL);
  }

  @Test
  void refuses_a_clock_before_1970() {
    var generator = generatorAt(Instant.parse("1969-12-31T23:59:59Z"));

    assertThatThrownBy(generator::next).isInstanceOf(IllegalStateException.class);
  }

  private static UuidV7Generator generatorAt(Instant instant) {
    return new UuidV7Generator(Clock.fixed(instant, ZoneOffset.UTC), new SecureRandom());
  }
}
