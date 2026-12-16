# SPDX-License-Identifier: Apache-2.0
"""Settings of the API documentation."""

from typing import Self, final
from urllib.parse import urlsplit

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

__all__ = ["ApiDocSettings"]


@final
class ApiDocSettings(BaseSettings):
    """Settings of the API documentation (``KICKSAAS_API_DOCS_*``).

    Attributes:
        enabled: whether ``/openapi.yaml`` and ``/docs`` are served; off in production if the
            operator wishes.
        identity_provider_url: base URL of the identity provider, without a trailing slash; it
            replaces the placeholder host of the contract. No default: it must be set whenever the
            documentation is served, and may be left out when it is not.
    """

    model_config = SettingsConfigDict(env_prefix="KICKSAAS_API_DOCS_", extra="forbid", frozen=True)

    enabled: bool = True
    identity_provider_url: str | None = None

    @field_validator("identity_provider_url")
    @classmethod
    def _base_http_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            msg = "identity_provider_url must be an HTTP(S) URL with a host"
            raise ValueError(msg)
        if value.endswith("/"):
            msg = "identity_provider_url must not end with a slash"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _url_when_enabled(self) -> Self:
        if self.enabled and self.identity_provider_url is None:
            msg = "identity_provider_url must be set when the documentation is served"
            raise ValueError(msg)
        return self
