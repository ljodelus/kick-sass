// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".
package com.afrixsolution.kicksaas.generated.http.model;

import java.net.URI;
import java.util.Objects;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonCreator;
import java.time.LocalDate;
import org.jspecify.annotations.Nullable;
import org.springframework.format.annotation.DateTimeFormat;
import java.time.OffsetDateTime;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;


import java.util.*;
import jakarta.annotation.Generated;

/**
 * Range of calendar dates; &#x60;end&#x60; is included and never before &#x60;start&#x60;.
 *
 * @param start Calendar date without time zone (`YYYY-MM-DD`); never an instant.
 * @param end Calendar date without time zone (`YYYY-MM-DD`); never an instant.
 */

@Generated(value = "org.openapitools.codegen.languages.SpringCodegen", comments = "Generator version: 7.27.0")
public record Period(
    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    @NotNull @Valid 
    @JsonProperty("start")
    LocalDate start,

    @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
    @NotNull @Valid 
    @JsonProperty("end")
    LocalDate end
) {
}
