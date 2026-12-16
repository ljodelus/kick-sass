// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.json;

import tools.jackson.core.JsonParser;
import tools.jackson.core.JsonToken;
import tools.jackson.databind.BeanDescription;
import tools.jackson.databind.DeserializationConfig;
import tools.jackson.databind.DeserializationContext;
import tools.jackson.databind.ValueDeserializer;
import tools.jackson.databind.deser.ValueDeserializerModifier;
import tools.jackson.databind.deser.std.DelegatingDeserializer;
import tools.jackson.databind.module.SimpleModule;

/**
 * Reads a date or a time only from a string: the contract writes them as ISO 8601 strings, and the
 * java.time deserializers would otherwise read a Unix timestamp, an array ({@code [2026,12,16]}) or
 * an empty array (as null). The coercion settings of Jackson do not reach those deserializers.
 */
public final class TextualDateTimeModule extends SimpleModule {

  private static final long serialVersionUID = 1L;

  /** Creates the module. */
  public TextualDateTimeModule() {
    super("kicksaas-textual-date-time");
    setDeserializerModifier(new Modifier());
  }

  /** Wraps the deserializer of every java.time type. */
  private static final class Modifier extends ValueDeserializerModifier {

    private static final long serialVersionUID = 1L;

    @Override
    public ValueDeserializer<?> modifyDeserializer(
        DeserializationConfig config,
        BeanDescription.Supplier description,
        ValueDeserializer<?> deserializer) {
      Class<?> type = description.getBeanClass();
      return type.getPackageName().equals("java.time")
          ? new TextOnlyDeserializer(deserializer)
          : deserializer;
    }
  }

  /** Refuses any token but a string, then lets the real deserializer read the string. */
  private static final class TextOnlyDeserializer extends DelegatingDeserializer {

    TextOnlyDeserializer(ValueDeserializer<?> delegate) {
      super(delegate);
    }

    @Override
    protected ValueDeserializer<?> newDelegatingInstance(ValueDeserializer<?> delegate) {
      return new TextOnlyDeserializer(delegate);
    }

    @Override
    public Object deserialize(JsonParser parser, DeserializationContext context) {
      if (!parser.hasToken(JsonToken.VALUE_STRING)) {
        return context.reportInputMismatch(
            handledType(), "A date or a time must be an ISO 8601 string");
      }
      return _delegatee.deserialize(parser, context);
    }
  }
}
