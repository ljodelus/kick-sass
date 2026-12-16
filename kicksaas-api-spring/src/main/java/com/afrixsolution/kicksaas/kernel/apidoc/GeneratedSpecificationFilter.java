// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.web.filter.OncePerRequestFilter;

/**
 * Hides the specification that springdoc builds from the controllers: Swagger UI needs springdoc's
 * generation to be on, but the only API document this backend publishes is the contract, at {@code
 * /openapi.yaml}. Only the configuration of Swagger UI stays reachable; every other path under
 * {@value #PREFIX} answers 404.
 */
public final class GeneratedSpecificationFilter extends OncePerRequestFilter {

  /** Path of springdoc's documents (its default). */
  static final String PREFIX = "/v3/api-docs";

  /** Configuration of Swagger UI, which points it at {@code /openapi.yaml}. */
  static final String SWAGGER_CONFIG = PREFIX + "/swagger-config";

  @Override
  protected boolean shouldNotFilter(HttpServletRequest request) {
    String path = request.getRequestURI().substring(request.getContextPath().length());
    boolean generated =
        path.equals(PREFIX) || path.startsWith(PREFIX + ".") || path.startsWith(PREFIX + "/");
    return !generated || path.equals(SWAGGER_CONFIG);
  }

  @Override
  protected void doFilterInternal(
      HttpServletRequest request, HttpServletResponse response, FilterChain chain)
      throws ServletException, IOException {
    response.sendError(HttpServletResponse.SC_NOT_FOUND);
  }
}
