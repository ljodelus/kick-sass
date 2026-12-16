# SPDX-License-Identifier: Apache-2.0
import re

from fastapi import FastAPI
from fastapi.testclient import TestClient

from kicksaas.kernel.apidoc.contract import ContractDocument
from kicksaas.kernel.apidoc.routes import SWAGGER_UI_PARAMETERS, SWAGGER_UI_VERSION, api_doc_router

DOCUMENT = ContractDocument("openapi: 3.1.1\n")


def _client() -> TestClient:
    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
    app.include_router(api_doc_router(DOCUMENT))
    return TestClient(app)


def test_serves_the_contract_as_yaml() -> None:
    response = _client().get("/openapi.yaml")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/yaml")
    assert response.text == DOCUMENT.text


def test_configures_swagger_ui_as_the_spring_backend() -> None:
    """The same parameters as springdoc gives; the Spring backend checks the same list."""
    page = _client().get("/docs").text

    assert SWAGGER_UI_PARAMETERS == {
        "url": "/openapi.yaml",
        "dom_id": "#swagger-ui",
        "deepLinking": True,
        "validatorUrl": "",
        "layout": "StandaloneLayout",
    }
    assert '"layout": "StandaloneLayout"' in page
    assert "presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset]" in page
    assert "plugins: [SwaggerUIBundle.plugins.DownloadUrl]" in page
    assert "<title>Swagger UI</title>" in page


def test_loads_every_script_and_style_with_its_integrity() -> None:
    page = _client().get("/docs").text
    loaded = re.findall(r'<(?:script src|link rel="stylesheet" href)="([^"]+)"([^>]*)>', page)

    assert len(loaded) == 4
    for url, attributes in loaded:
        assert url.startswith(f"https://cdn.jsdelivr.net/npm/swagger-ui-dist@{SWAGGER_UI_VERSION}/")
        assert re.search(r'integrity="sha384-[A-Za-z0-9+/]{64}"', attributes)
        assert 'crossorigin="anonymous"' in attributes


def test_loads_nothing_from_another_host() -> None:
    page = _client().get("/docs").text
    hosts = set(re.findall(r'(?:src|href)="https://([^/"]+)/', page))

    assert hosts == {"cdn.jsdelivr.net"}
