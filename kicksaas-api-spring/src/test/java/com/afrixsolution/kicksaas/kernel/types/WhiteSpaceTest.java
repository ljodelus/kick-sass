// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class WhiteSpaceTest {

  /** The 25 characters of the Unicode property White_Space. */
  private static final String UNICODE_WHITE_SPACE =
      "\t\n\u000B\f\r \u0085\u00A0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007"
          + "\u2008\u2009\u200A\u2028\u2029\u202F\u205F\u3000";

  @ParameterizedTest
  @ValueSource(
      ints = {
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24
      })
  void strips_each_unicode_white_space(int index) {
    var space = String.valueOf(UNICODE_WHITE_SPACE.charAt(index));

    assertThat(WhiteSpace.strip(space + "note" + space)).isEqualTo("note");
  }

  @ParameterizedTest
  @ValueSource(strings = {"\u001C", "\u001F", "\u200B", "\uFEFF"})
  void keeps_what_unicode_does_not_call_white_space(String other) {
    assertThat(WhiteSpace.strip(other + "note" + other)).isEqualTo(other + "note" + other);
  }

  @ParameterizedTest
  @ValueSource(strings = {"", " ", "\u00A0\u3000"})
  void strips_a_blank_text_to_nothing(String text) {
    assertThat(WhiteSpace.strip(text)).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(strings = {"a b", "a\u00A0b"})
  void keeps_the_white_space_inside(String text) {
    assertThat(WhiteSpace.strip(text)).isEqualTo(text);
  }
}
