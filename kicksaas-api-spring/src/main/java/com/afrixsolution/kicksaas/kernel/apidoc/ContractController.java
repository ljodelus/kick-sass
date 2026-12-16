// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Serves the contract at {@code /openapi.yaml}; Swagger UI, at {@code /docs}, shows this document
 * and never a specification built by the backend.
 */
@RestController
public class ContractController {

  /** Media type of a YAML document (RFC 9512). */
  static final MediaType YAML = MediaType.parseMediaType("application/yaml");

  private final ContractDocument document;

  /**
   * Creates the controller.
   *
   * @param document the contract, loaded at startup
   */
  public ContractController(ContractDocument document) {
    this.document = document;
  }

  /** Returns the contract. */
  @GetMapping("/openapi.yaml")
  public ResponseEntity<String> contract() {
    return ResponseEntity.ok().contentType(YAML).body(document.text());
  }
}
