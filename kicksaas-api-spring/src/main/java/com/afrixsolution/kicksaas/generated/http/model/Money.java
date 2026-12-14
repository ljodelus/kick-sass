// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".
package com.afrixsolution.kicksaas.generated.http.model;

import java.net.URI;
import java.util.Objects;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonCreator;
import org.jspecify.annotations.Nullable;
import java.time.OffsetDateTime;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;


import java.util.*;
import jakarta.annotation.Generated;

/**
 * Monetary amount with an explicit currency. Never a floating-point number. The scale never exceeds the precision of the currency; rounding happens only where the contract says so. 
 *
 * @param amount Decimal amount, with a dot as decimal separator.
 * @param currency ISO 4217 currency code.
 */

@Generated(value = "org.openapitools.codegen.languages.SpringCodegen", comments = "Generator version: 7.27.0")
public record Money(
    @NotNull @Pattern(regexp = "^-?[0-9]{1,15}(\\.[0-9]{1,4})?$") 
    @JsonProperty("amount")
    String amount,

    @NotNull @Pattern(regexp = "^[A-Z]{3}$") 
    @JsonProperty("currency")
    String currency
) {
}
