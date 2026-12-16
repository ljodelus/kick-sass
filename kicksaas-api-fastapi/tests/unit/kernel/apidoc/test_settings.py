# SPDX-License-Identifier: Apache-2.0
import pytest
from pydantic import ValidationError

from kicksaas.kernel.apidoc.settings import ApiDocSettings

IDENTITY_PROVIDER = "https://id.test.example.org"


def test_reads_the_settings_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL", IDENTITY_PROVIDER)
    monkeypatch.setenv("KICKSAAS_API_DOCS_ENABLED", "false")

    settings = ApiDocSettings()

    assert settings.identity_provider_url == IDENTITY_PROVIDER
    assert not settings.enabled


def test_requires_the_identity_provider_url_when_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL", raising=False)
    monkeypatch.delenv("KICKSAAS_API_DOCS_ENABLED", raising=False)

    with pytest.raises(ValidationError, match="must be set"):
        ApiDocSettings()


def test_needs_no_identity_provider_url_when_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL", raising=False)
    monkeypatch.setenv("KICKSAAS_API_DOCS_ENABLED", "false")

    assert ApiDocSettings().identity_provider_url is None


@pytest.mark.parametrize(
    "url",
    [
        "ftp://id.example.org",
        "id.example.org",
        "https://id.example.org/",
        "https:id.example.org",
        "https:///realms",
    ],
)
def test_refuses_an_identity_provider_url_that_is_not_a_base_http_url(url: str) -> None:
    with pytest.raises(ValidationError):
        ApiDocSettings(identity_provider_url=url)
