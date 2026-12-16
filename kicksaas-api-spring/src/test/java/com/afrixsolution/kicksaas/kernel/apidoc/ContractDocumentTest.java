// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;

class ContractDocumentTest {

  private static final URI IDENTITY_PROVIDER = URI.create("https://id.test.example.org");

  @Test
  void serves_the_same_bytes_as_the_copy_of_the_fastapi_backend() throws IOException {
    var copy =
        Files.readString(
            Path.of("../kicksaas-api-fastapi/src/kicksaas/generated/openapi.yaml"),
            StandardCharsets.UTF_8);

    assertThat(ContractDocument.load(IDENTITY_PROVIDER).text())
        .isEqualTo(copy.replace(ContractDocument.PLACEHOLDER, IDENTITY_PROVIDER.toString()));
  }

  @Test
  void serves_the_contract_with_the_configured_identity_provider() throws IOException {
    var contract =
        Files.readString(Path.of("../contracts/openapi.yaml"), StandardCharsets.UTF_8)
                .replace("\r\n", "\n")
                .stripTrailing()
            + "\n";

    var document = ContractDocument.load(IDENTITY_PROVIDER);

    assertThat(contract).contains(ContractDocument.PLACEHOLDER);
    assertThat(document.text())
        .isEqualTo(contract.replace(ContractDocument.PLACEHOLDER, IDENTITY_PROVIDER.toString()))
        .doesNotContain(ContractDocument.PLACEHOLDER);
  }
}
