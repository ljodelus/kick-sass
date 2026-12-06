// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".
package com.afrixsolution.kicksaas.generated.http.model;

import java.net.URI;
import java.util.Objects;
import com.afrixsolution.kicksaas.generated.http.model.ProblemFieldError;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonSetter;
import com.fasterxml.jackson.annotation.Nulls;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.jspecify.annotations.Nullable;
import java.time.OffsetDateTime;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;


import java.util.*;
import jakarta.annotation.Generated;

/**
 * Error response (RFC 9457), served as &#x60;application/problem+json&#x60;. The &#x60;code&#x60; is stable and documented by each operation; clients translate it. No technical trace is ever returned. 
 *
 * @param type URI of the problem type, independent of the deployment: `urn:kicksaas:problem:` followed by the `code` in lower case, words separated by hyphens. 
 * @param title Short, human-readable summary of the problem type.
 * @param status HTTP status code.
 * @param code Stable error code, identical in both backends.
 * @param detail Human-readable explanation of this occurrence.
 * @param instance URI reference identifying this occurrence.
 * @param correlationId Correlation identifier, always present: the W3C Trace Context trace-id of the request at the origin. The API starts a new trace at its entry for callers it does not trust, so a client never chooses this identifier. Shown to the user so that support can find the logs and traces. 
 * @param errors Invalid members or parameters of the request, for validation errors.
 */

@Generated(value = "org.openapitools.codegen.languages.SpringCodegen", comments = "Generator version: 7.27.0")
public record Problem(
    @NotNull @Pattern(regexp = "^urn:kicksaas:problem:[a-z][a-z0-9-]{2,63}$") @Size(max = 85) 
    @JsonProperty("type")
    String type,

    @NotNull @Size(max = 200) 
    @JsonProperty("title")
    String title,

    @NotNull @Min(value = 400) @Max(value = 599) 
    @JsonProperty("status")
    Integer status,

    @NotNull @Pattern(regexp = "^[A-Z][A-Z0-9_]{2,63}$") 
    @JsonProperty("code")
    String code,

    @Size(max = 1000) 
    @JsonProperty("detail")
    @Nullable String detail,

    @Size(max = 2048) 
    @JsonProperty("instance")
    @Nullable String instance,

    @NotNull @Pattern(regexp = "^(?!0{32})[0-9a-f]{32}$") 
    @JsonProperty("correlation_id")
    String correlationId,

    @NullRejected
    @Size(max = 100) 
    @JsonProperty("errors")
    @Nullable List<@Valid ProblemFieldError> errors
) {
}
