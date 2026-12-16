# SPDX-License-Identifier: Apache-2.0
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from kicksaas.bootstrap.container import Container
from kicksaas.bootstrap.main import create_app
from kicksaas.kernel.apidoc.contract import ContractDocument
from kicksaas.kernel.apidoc.settings import ApiDocSettings
from kicksaas.kernel.types import OrganizationId
from kicksaas.modules.example.api import NewNote

SETTINGS = ApiDocSettings(identity_provider_url="https://id.test")


def test_serves_the_contract_with_the_configured_identity_provider() -> None:
    with TestClient(create_app(SETTINGS)) as client:
        response = client.get("/openapi.yaml")

    assert response.status_code == 200
    assert response.text == ContractDocument.load("https://id.test").text
    assert "https://id.test/realms/" in response.text


def test_serves_swagger_ui_on_the_contract() -> None:
    with TestClient(create_app(SETTINGS)) as client:
        response = client.get("/docs")

    assert response.status_code == 200
    assert '"url": "/openapi.yaml"' in response.text


@pytest.mark.parametrize(
    "path", ["/openapi.json", "/redoc", "/v3/api-docs", "/docs/oauth2-redirect"]
)
def test_publishes_no_specification_of_its_own(path: str) -> None:
    with TestClient(create_app(SETTINGS)) as client:
        assert client.get(path).status_code == 404


def test_starts_without_identity_provider_url_and_serves_no_documentation_when_disabled() -> None:
    with TestClient(create_app(ApiDocSettings(enabled=False))) as client:
        assert client.get("/openapi.yaml").status_code == 404
        assert client.get("/docs").status_code == 404


def test_wires_the_example_module() -> None:
    with TestClient(create_app(SETTINGS)) as client:
        container: Container = client.app_state["container"]
        created = container.example.create_note(NewNote(OrganizationId(uuid4()), "Hi"))

    assert created.note_id.version == 7
