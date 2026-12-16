# SPDX-License-Identifier: Apache-2.0
"""Routes of the API documentation: the contract and Swagger UI."""

import json
from typing import Final

from fastapi import APIRouter, Response
from fastapi.responses import HTMLResponse

from kicksaas.kernel.apidoc.contract import ContractDocument

__all__ = ["SWAGGER_UI_PARAMETERS", "SWAGGER_UI_VERSION", "YAML", "api_doc_router"]

SWAGGER_UI_VERSION: Final = "5.34.0"
"""Version of Swagger UI: the one the Spring backend serves through springdoc."""

_CDN: Final = f"https://cdn.jsdelivr.net/npm/swagger-ui-dist@{SWAGGER_UI_VERSION}"

# Subresource integrity of the files loaded from the CDN (SHA-384 of swagger-ui-dist 5.34.0, the
# same bytes as the webjar the Spring backend serves). A changed file is refused by the browser.
_STYLES: Final = (
    ("swagger-ui.css", "sha384-4c3vsE5f+trhFyHrFrLM1fFGUn531NIaC7dcqEWIJdoRQJ5CkJbSuSCwXLpaS1KF"),
    ("index.css", "sha384-pd+fQW+AqyFNgxO+hGO+94d4B8V/tR7ZhKfNBEgdwEM57ClTb5rZ+8vAzjh1Ojj1"),
)
_SCRIPTS: Final = (
    (
        "swagger-ui-bundle.js",
        "sha384-9Td7MKiIr2S83E1kZyyVi8KdJw/S8CpAvu0llLyMeg0xq/hDGiZJfVn0fV4llCmK",
    ),
    (
        "swagger-ui-standalone-preset.js",
        "sha384-My2aDM4r2Mbm3ybHcubKm9O9U8FEjvF/O5nGvE9YK5dzqOTbWEKa79RPJ1krdMaF",
    ),
)

SWAGGER_UI_PARAMETERS: Final = {
    "url": "/openapi.yaml",
    "dom_id": "#swagger-ui",
    "deepLinking": True,
    "validatorUrl": "",
    "layout": "StandaloneLayout",
}
"""Parameters of Swagger UI, the same as springdoc gives in the Spring backend.

The presets (``apis`` and the standalone preset) and the ``DownloadUrl`` plugin are added by the
page, as springdoc does.
"""

YAML: Final = "application/yaml"
"""Media type of a YAML document (RFC 9512)."""


def _swagger_ui_page() -> str:
    loaded = 'integrity="{sri}" crossorigin="anonymous"'
    styles = "\n".join(
        f'    <link rel="stylesheet" href="{_CDN}/{name}" {loaded.format(sri=sri)}>'
        for name, sri in _STYLES
    )
    scripts = "\n".join(
        f'    <script src="{_CDN}/{name}" {loaded.format(sri=sri)}></script>'
        for name, sri in _SCRIPTS
    )
    parameters = json.dumps(SWAGGER_UI_PARAMETERS)
    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <title>Swagger UI</title>
{styles}
    <link rel="icon" type="image/png" href="{_CDN}/favicon-32x32.png" sizes="32x32">
    <link rel="icon" type="image/png" href="{_CDN}/favicon-16x16.png" sizes="16x16">
  </head>
  <body>
    <div id="swagger-ui"></div>
{scripts}
    <script>
      window.ui = SwaggerUIBundle(Object.assign({parameters}, {{
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
        plugins: [SwaggerUIBundle.plugins.DownloadUrl]
      }}));
    </script>
  </body>
</html>
"""


def api_doc_router(document: ContractDocument) -> APIRouter:
    """Builds the routes that serve the contract and Swagger UI.

    The backend never builds a specification of its own: Swagger UI shows the contract.

    Args:
        document: the contract, loaded at startup.

    Returns:
        A router with ``/openapi.yaml`` and ``/docs``, left out of any generated specification.
    """
    router = APIRouter(include_in_schema=False)
    page = _swagger_ui_page()

    @router.get("/openapi.yaml")
    async def contract() -> Response:
        return Response(content=document.text, media_type=YAML)

    @router.get("/docs")
    async def swagger_ui() -> HTMLResponse:
        return HTMLResponse(page)

    return router
