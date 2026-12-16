# SPDX-License-Identifier: Apache-2.0
"""Entry point of the FastAPI backend and its composition root.

Run with ``uvicorn kicksaas.bootstrap.main:create_app --factory``: nothing is built at import time.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import TypedDict

from fastapi import FastAPI

from kicksaas.bootstrap.container import Container
from kicksaas.bootstrap.kernel_ports import (
    NotWiredAccessDecision,
    NotWiredActorContext,
    NotWiredMaintenance,
    NotWiredModuleActivation,
    NotWiredQuotaPolicy,
)
from kicksaas.bootstrap.modules import register_modules
from kicksaas.kernel.apidoc.contract import ContractDocument
from kicksaas.kernel.apidoc.routes import api_doc_router
from kicksaas.kernel.apidoc.settings import ApiDocSettings
from kicksaas.kernel.id.uuid7 import UuidV7Generator

__all__ = ["create_app"]


class _State(TypedDict):
    container: Container


def _build_container() -> Container:
    ids = UuidV7Generator()
    return Container(
        ids=ids,
        actor_context=NotWiredActorContext(),
        access_decision=NotWiredAccessDecision(),
        module_activation=NotWiredModuleActivation(),
        quota_policy=NotWiredQuotaPolicy(),
        maintenance=NotWiredMaintenance(),
        example=register_modules(ids),
    )


@asynccontextmanager
async def _lifespan(_app: FastAPI) -> AsyncIterator[_State]:
    yield {"container": _build_container()}


def create_app(api_docs: ApiDocSettings | None = None) -> FastAPI:
    """Builds the application.

    Args:
        api_docs: settings of the API documentation; read from the environment when absent.

    Returns:
        The application. It builds no specification of its own: ``/openapi.yaml`` serves the
        contract, and Swagger UI at ``/docs`` shows it.
    """
    settings = api_docs if api_docs is not None else ApiDocSettings()
    app = FastAPI(
        title="KickSaaS API",
        lifespan=_lifespan,
        openapi_url=None,
        docs_url=None,
        redoc_url=None,
    )
    if settings.enabled and settings.identity_provider_url is not None:
        document = ContractDocument.load(settings.identity_provider_url)
        app.include_router(api_doc_router(document))
    return app
