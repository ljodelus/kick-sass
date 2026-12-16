// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.id;

import com.afrixsolution.kicksaas.kernel.types.IdGenerator;
import java.security.SecureRandom;
import java.time.Clock;
import java.util.Objects;
import java.util.UUID;

/**
 * Generates UUID version 7 (RFC 9562, section 5.7): 48 bits of Unix time in milliseconds, then 74
 * random bits. Identifiers created in different milliseconds sort by creation time; identifiers
 * created in the same millisecond are not ordered among themselves.
 *
 * <p>Known difference with the FastAPI backend, which uses {@code uuid.uuid7()} of the Python
 * standard library: there, the clock is the system clock, not an injected one, and a counter keeps
 * identifiers of the same millisecond in creation order. Both are valid UUID version 7.
 */
public final class UuidV7Generator implements IdGenerator {

  private static final long VERSION_7 = 0x7000L;
  private static final long VARIANT_RFC_9562 = 0x8000_0000_0000_0000L;
  private static final long MAX_TIMESTAMP = (1L << 48) - 1;

  private final Clock clock;
  private final SecureRandom random;

  /**
   * Creates a generator.
   *
   * @param clock source of the time stamp; a fixed clock in tests
   * @param random source of the random bits
   */
  public UuidV7Generator(Clock clock, SecureRandom random) {
    this.clock = Objects.requireNonNull(clock, "clock");
    this.random = Objects.requireNonNull(random, "random");
  }

  @Override
  public UUID next() {
    long millis = clock.millis();
    if (millis < 0 || millis > MAX_TIMESTAMP) {
      throw new IllegalStateException("Clock outside the range of UUID version 7: " + millis);
    }
    long randomA = random.nextLong() & 0x0FFFL;
    long randomB = random.nextLong() & 0x3FFF_FFFF_FFFF_FFFFL;
    long mostSignificant = (millis << 16) | VERSION_7 | randomA;
    long leastSignificant = VARIANT_RFC_9562 | randomB;
    return new UUID(mostSignificant, leastSignificant);
  }
}
