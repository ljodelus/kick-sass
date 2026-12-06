// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".
package com.afrixsolution.kicksaas.generated.http.model;

import java.net.URI;
import java.util.Objects;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonSetter;
import com.fasterxml.jackson.annotation.Nulls;
import org.jspecify.annotations.Nullable;
import java.time.OffsetDateTime;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;


import java.util.*;
import jakarta.annotation.Generated;

/**
 * One invalid member of the request body (&#x60;pointer&#x60;) or one invalid parameter (&#x60;parameter&#x60;): exactly one of the two is present. 
 *
 * @param pointer JSON Pointer (RFC 6901) to the invalid member of the request body.
 * @param parameter Name of the invalid query, path or header parameter.
 * @param code Stable code of the validation rule.
 */

@Generated(value = "org.openapitools.codegen.languages.SpringCodegen", comments = "Generator version: 7.27.0")
public record ProblemFieldError(
    @NullRejected
    @Size(max = 200) 
    @JsonProperty("pointer")
    @Nullable String pointer,

    @NullRejected
    @Size(max = 100) 
    @JsonProperty("parameter")
    @Nullable String parameter,

    @NotNull @Pattern(regexp = "^[A-Z][A-Z0-9_]{2,63}$") 
    @JsonProperty("code")
    String code
) {
}
