// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/**
 * The contract as this backend serves it: the file {@code contracts/openapi.yaml}, unchanged except
 * for two steps that both backends apply alike: line ends normalized to LF with one final newline
 * (as the generator writes its copy), then the placeholder host of the identity provider replaced
 * by the configured one.
 */
public final class ContractDocument {

  /** Placeholder host of the identity provider in the contract. */
  static final String PLACEHOLDER = "https://auth.example.com";

  /** Where the build copies the contract, on the class path. */
  static final String RESOURCE = "/contract/openapi.yaml";

  private final String text;

  private ContractDocument(String text) {
    this.text = text;
  }

  /**
   * Loads the contract copied by the build and replaces the placeholder host.
   *
   * @param identityProviderUrl base URL of the identity provider
   * @return the document to serve
   */
  public static ContractDocument load(URI identityProviderUrl) {
    Objects.requireNonNull(identityProviderUrl, "identityProviderUrl");
    try (InputStream input = ContractDocument.class.getResourceAsStream(RESOURCE)) {
      if (input == null) {
        throw new IllegalStateException("Contract not found on the class path: " + RESOURCE);
      }
      String original = new String(input.readAllBytes(), StandardCharsets.UTF_8);
      String normalized = original.replace("\r\n", "\n").stripTrailing() + "\n";
      return new ContractDocument(normalized.replace(PLACEHOLDER, identityProviderUrl.toString()));
    } catch (IOException e) {
      throw new UncheckedIOException("Cannot read the contract " + RESOURCE, e);
    }
  }

  /** Returns the text of the document. */
  public String text() {
    return text;
  }
}
