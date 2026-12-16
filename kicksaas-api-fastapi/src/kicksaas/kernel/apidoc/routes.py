# SPDX-License-Identifier: Apache-2.0
"""Routes of the API documentation: the contract and Swagger UI."""

from fastapi import APIRouter, Response
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

from kicksaas.kernel.apidoc.contract import ContractDocument

__all__ = ["SWAGGER_UI_VERSION", "api_doc_router"]

SWAGGER_UI_VERSION = "5.34.0"
"""Version of Swagger UI: the one the Spring backend serves through springdoc."""

_SWAGGER_UI = f"https://cdn.jsdelivr.net/npm/swagger-ui-dist@{SWAGGER_UI_VERSION}"

YAML = "application/yaml"
"""Media type of a YAML document (RFC 9512)."""


def api_doc_router(document: ContractDocument) -> APIRouter:
    """Builds the routes that serve the contract and Swagger UI.

    The backend never builds a specification of its own: Swagger UI shows the contract.

    Args:
        document: the contract, loaded at startup.

    Returns:
        A router with ``/openapi.yaml`` and ``/docs``, left out of any generated specification.
    """
    router = APIRouter(include_in_schema=False)

    @router.get("/openapi.yaml")
    async def contract() -> Response:
        return Response(content=document.text, media_type=YAML)

    @router.get("/docs")
    async def swagger_ui() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url="/openapi.yaml",
            title="KickSaaS API",
            swagger_js_url=f"{_SWAGGER_UI}/swagger-ui-bundle.js",
            swagger_css_url=f"{_SWAGGER_UI}/swagger-ui.css",
        )

    return router
