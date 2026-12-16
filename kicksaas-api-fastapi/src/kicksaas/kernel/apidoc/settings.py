# SPDX-License-Identifier: Apache-2.0
"""Settings of the API documentation."""

from typing import final
from urllib.parse import urlsplit

from pydantic import field_validator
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
            documentation is served.
    """

    model_config = SettingsConfigDict(env_prefix="KICKSAAS_API_DOCS_", extra="forbid", frozen=True)

    enabled: bool = True
    identity_provider_url: str

    @field_validator("identity_provider_url")
    @classmethod
    def _base_http_url(cls, value: str) -> str:
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.netloc:
            msg = "identity_provider_url must be an HTTP(S) URL"
            raise ValueError(msg)
        if value.endswith("/"):
            msg = "identity_provider_url must not end with a slash"
            raise ValueError(msg)
        return value
