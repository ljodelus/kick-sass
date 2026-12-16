# SPDX-License-Identifier: Apache-2.0
from pathlib import Path

import pytest
from pydantic import ValidationError

from kicksaas.kernel.apidoc.contract import PLACEHOLDER, ContractDocument
from kicksaas.kernel.apidoc.settings import ApiDocSettings

IDENTITY_PROVIDER = "https://id.test.example.org"
CONTRACT = Path(__file__).parents[4] / "contracts" / "openapi.yaml"


def test_serves_the_contract_with_the_configured_identity_provider() -> None:
    contract = CONTRACT.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip() + "\n"

    document = ContractDocument.load(IDENTITY_PROVIDER)

    assert PLACEHOLDER in contract
    assert document.text == contract.replace(PLACEHOLDER, IDENTITY_PROVIDER)
    assert PLACEHOLDER not in document.text


def test_reads_the_settings_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL", IDENTITY_PROVIDER)
    monkeypatch.setenv("KICKSAAS_API_DOCS_ENABLED", "false")

    settings = ApiDocSettings()

    assert settings.identity_provider_url == IDENTITY_PROVIDER
    assert not settings.enabled


def test_requires_the_identity_provider_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL", raising=False)

    with pytest.raises(ValidationError):
        ApiDocSettings()


@pytest.mark.parametrize(
    "url", ["ftp://id.example.org", "id.example.org", "https://id.example.org/"]
)
def test_refuses_an_identity_provider_url_that_is_not_a_base_http_url(url: str) -> None:
    with pytest.raises(ValidationError):
        ApiDocSettings(identity_provider_url=url)
