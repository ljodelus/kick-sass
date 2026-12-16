// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import java.util.Objects;

/**
 * White space as Unicode defines it (property {@code White_Space}), the same set in both backends:
 * {@link String#strip()} keeps the no-break spaces (U+00A0, U+2007, U+202F) and U+0085, and the
 * Python {@code str.strip()} also removes U+001C to U+001F.
 */
public final class WhiteSpace {

  private WhiteSpace() {}

  /**
   * Removes the leading and trailing white space of a text.
   *
   * @param text the text
   * @return the text without leading and trailing white space
   */
  public static String strip(String text) {
    Objects.requireNonNull(text, "text");
    int start = 0;
    int end = text.length();
    while (start < end && isWhiteSpace(text.charAt(start))) {
      start++;
    }
    while (end > start && isWhiteSpace(text.charAt(end - 1))) {
      end--;
    }
    return text.substring(start, end);
  }

  /**
   * Tells whether a character has the Unicode property {@code White_Space}. All of them are in the
   * basic multilingual plane, so one UTF-16 unit is enough.
   *
   * @param c the character
   * @return {@code true} for one of the 25 white space characters of Unicode
   */
  public static boolean isWhiteSpace(char c) {
    return switch (c) {
      case '\t',
          '\n',
          '\u000B',
          '\f',
          '\r',
          ' ',
          '\u0085',
          '\u00A0',
          '\u1680',
          '\u2028',
          '\u2029',
          '\u202F',
          '\u205F',
          '\u3000' ->
          true;
      default -> c >= '\u2000' && c <= '\u200A';
    };
  }
}
