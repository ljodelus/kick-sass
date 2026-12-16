// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.json;

import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.MapperFeature;
import tools.jackson.databind.cfg.CoercionAction;
import tools.jackson.databind.cfg.CoercionInputShape;
import tools.jackson.databind.json.JsonMapper;
import tools.jackson.databind.type.LogicalType;

/**
 * Rules of the JSON mapper for the requests, the same as the FastAPI backend: requests are closed
 * (an unknown property is refused), scalars are never converted (a string is not read as a number,
 * a number is not read as a string, a date is never a number), and {@code NullRejected} refuses an
 * explicit null.
 */
public final class JsonRules {

  private JsonRules() {}

  /**
   * Applies the rules to a mapper builder.
   *
   * @param builder the builder of the mapper used for HTTP requests
   * @return the same builder
   */
  public static JsonMapper.Builder apply(JsonMapper.Builder builder) {
    return builder
        .addModule(new NullRejectedModule())
        .addModule(new TextualDateTimeModule())
        .enable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
        .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
        .withCoercionConfig(LogicalType.Textual, JsonRules::refuseNonText)
        .withCoercionConfig(LogicalType.DateTime, JsonRules::refuseNonText)
        .withCoercionConfig(LogicalType.Integer, JsonRules::refuseText)
        .withCoercionConfig(LogicalType.Float, JsonRules::refuseText)
        .withCoercionConfig(LogicalType.Boolean, JsonRules::refuseText);
  }

  private static void refuseNonText(tools.jackson.databind.cfg.MutableCoercionConfig config) {
    config
        .setCoercion(CoercionInputShape.Integer, CoercionAction.Fail)
        .setCoercion(CoercionInputShape.Float, CoercionAction.Fail)
        .setCoercion(CoercionInputShape.Boolean, CoercionAction.Fail);
  }

  private static void refuseText(tools.jackson.databind.cfg.MutableCoercionConfig config) {
    config
        .setCoercion(CoercionInputShape.String, CoercionAction.Fail)
        .setCoercion(CoercionInputShape.EmptyString, CoercionAction.Fail);
  }
}
