// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.apidoc;

import java.net.URI;
import java.util.Objects;
import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * Settings of the API documentation ({@code kicksaas.api-docs}).
 *
 * @param enabled whether {@code /openapi.yaml} and {@code /docs} are served; off in production if
 *     the operator wishes
 * @param identityProviderUrl base URL of the identity provider, without a trailing slash; it
 *     replaces the placeholder host of the contract
 */
@ConfigurationProperties("kicksaas.api-docs")
public record ApiDocProperties(boolean enabled, URI identityProviderUrl) {

  /** Rejects a URL that is not absolute HTTP(S) with a host, or that ends with a slash. */
  public ApiDocProperties {
    Objects.requireNonNull(identityProviderUrl, "identityProviderUrl");
    String scheme = identityProviderUrl.getScheme();
    if ((!"https".equals(scheme) && !"http".equals(scheme))
        || identityProviderUrl.getHost() == null) {
      throw new IllegalArgumentException(
          "identity-provider-url must be an HTTP(S) URL with a host");
    }
    if (identityProviderUrl.toString().endsWith("/")) {
      throw new IllegalArgumentException("identity-provider-url must not end with a slash");
    }
  }
}
