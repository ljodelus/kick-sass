// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.json;

import com.afrixsolution.kicksaas.generated.http.model.NullRejected;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.lang.reflect.RecordComponent;
import java.util.Arrays;
import java.util.Set;
import java.util.stream.Collectors;
import tools.jackson.core.JsonParser;
import tools.jackson.databind.BeanDescription;
import tools.jackson.databind.DeserializationConfig;
import tools.jackson.databind.DeserializationContext;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ValueDeserializer;
import tools.jackson.databind.deser.ValueDeserializerModifier;
import tools.jackson.databind.deser.std.DelegatingDeserializer;
import tools.jackson.databind.module.SimpleModule;
import tools.jackson.databind.util.TokenBuffer;

/**
 * Gives its meaning to {@link NullRejected} on the generated records: an absent property stays
 * {@code null}, an explicit {@code null} is refused. Jackson's own {@code Nulls.FAIL} would refuse
 * the absence too.
 */
public final class NullRejectedModule extends SimpleModule {

  private static final long serialVersionUID = 1L;

  /** Creates the module. */
  public NullRejectedModule() {
    super("kicksaas-null-rejected");
    setDeserializerModifier(new Modifier());
  }

  /** Names, in JSON, of the components of a record marked {@link NullRejected}. */
  static Set<String> rejectedNames(Class<?> type) {
    RecordComponent[] components = type.getRecordComponents();
    if (components == null) {
      return Set.of();
    }
    return Arrays.stream(components)
        .filter(component -> component.isAnnotationPresent(NullRejected.class))
        .map(NullRejectedModule::jsonName)
        .collect(Collectors.toUnmodifiableSet());
  }

  private static String jsonName(RecordComponent component) {
    JsonProperty property = component.getAnnotation(JsonProperty.class);
    return property == null || property.value().isEmpty() ? component.getName() : property.value();
  }

  /** Wraps the deserializer of each record that has at least one component marked. */
  private static final class Modifier extends ValueDeserializerModifier {

    private static final long serialVersionUID = 1L;

    @Override
    public ValueDeserializer<?> modifyDeserializer(
        DeserializationConfig config,
        BeanDescription.Supplier description,
        ValueDeserializer<?> deserializer) {
      Set<String> names = rejectedNames(description.getBeanClass());
      return names.isEmpty() ? deserializer : new NullRejectingDeserializer(deserializer, names);
    }
  }

  /** Reads the object once to look for explicit nulls, then replays it to the real deserializer. */
  private static final class NullRejectingDeserializer extends DelegatingDeserializer {

    private final Set<String> names;

    NullRejectingDeserializer(ValueDeserializer<?> delegate, Set<String> names) {
      super(delegate);
      this.names = names;
    }

    @Override
    protected ValueDeserializer<?> newDelegatingInstance(ValueDeserializer<?> delegate) {
      return new NullRejectingDeserializer(delegate, names);
    }

    @Override
    public Object deserialize(JsonParser parser, DeserializationContext context) {
      TokenBuffer buffer = context.bufferAsCopyOfValue(parser);
      try (JsonParser inspected = buffer.asParserOnFirstToken(context)) {
        JsonNode tree = context.readTree(inspected);
        for (String name : names) {
          JsonNode value = tree.get(name);
          if (value != null && value.isNull()) {
            return context.reportInputMismatch(
                handledType(), "Property \"%s\" may be absent but never null", name);
          }
        }
      }
      try (JsonParser replay = buffer.asParserOnFirstToken(context)) {
        return _delegatee.deserialize(replay, context);
      }
    }
  }
}
