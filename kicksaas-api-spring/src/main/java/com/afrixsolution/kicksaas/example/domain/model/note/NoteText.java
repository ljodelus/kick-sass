// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.example.domain.model.note;

import com.afrixsolution.kicksaas.kernel.types.WhiteSpace;
import java.util.Objects;

/**
 * Text of a note: not blank, at most {@value #MAX_LENGTH} characters (code points), without leading
 * or trailing white space (Unicode {@code White_Space}). It may carry personal data, so {@link
 * #toString()} masks it.
 *
 * @param value the text
 */
public record NoteText(String value) {

  /** Longest text accepted, in characters (code points). */
  public static final int MAX_LENGTH = 500;

  /** Trims the text and rejects it if it is blank or too long. */
  public NoteText {
    Objects.requireNonNull(value, "value");
    value = WhiteSpace.strip(value);
    if (value.isEmpty()) {
      throw new InvalidNoteText("The text of a note must not be blank");
    }
    if (value.codePointCount(0, value.length()) > MAX_LENGTH) {
      throw new InvalidNoteText("The text of a note has at most " + MAX_LENGTH + " characters");
    }
  }

  @Override
  public String toString() {
    return "NoteText[***]";
  }
}
