// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".
package com.afrixsolution.kicksaas.generated.http.model;

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * Marks an optional property that is not nullable in the contract: when it is absent, the record
 * component is null; when the request sets it to null, the backend's JSON mapper refuses the request.
 */
@Documented
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.RECORD_COMPONENT, ElementType.PARAMETER, ElementType.FIELD, ElementType.METHOD})
public @interface NullRejected {}
