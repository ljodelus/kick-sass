# SPDX-License-Identifier: Apache-2.0
"""Routes written by hand for contract.yaml, on its generated models: their specification is equal to it."""

from typing import Annotated, Any
from uuid import UUID

from fastapi import FastAPI, Header, Query, Response, Security, status
from fastapi.security import OpenIdConnect
from kicksaas.generated.http.models import Note, NoteCreate, NotePage, Problem

app_security = OpenIdConnect(
    openIdConnectUrl="https://auth.example.com/realms/workspace/.well-known/openid-configuration",
    scheme_name="app",
    auto_error=False,
)

Caller = Annotated[str | None, Security(app_security)]
OrganizationId = Annotated[UUID, Header(alias="Organization-Id")]


def problem(*codes: int) -> dict[int | str, dict[str, Any]]:
    """Declares error responses: a Problem, as application/problem+json."""
    content = {"application/problem+json": {"schema": {"$ref": "#/components/schemas/Problem"}}}
    return {code: {"model": Problem, "content": content} for code in codes}


api = FastAPI()


@api.get("/v1/app/notes", tags=["notes"], operation_id="listNotes", response_model=NotePage, responses=problem(404))
def list_notes(
    _caller: Caller,
    organization_id: OrganizationId,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
) -> Any:
    """Lists notes."""
    raise NotImplementedError


@api.post(
    "/v1/app/notes",
    tags=["notes"],
    operation_id="createNote",
    status_code=status.HTTP_201_CREATED,
    response_model=Note,
    responses=problem(422),
)
def create_note(
    _caller: Caller,
    organization_id: OrganizationId,
    idempotency_key: Annotated[UUID, Header(alias="Idempotency-Key")],
    body: NoteCreate,
) -> Any:
    """Creates a note."""
    raise NotImplementedError


@api.get(
    "/v1/public/ping",
    tags=["notes"],
    operation_id="ping",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    openapi_extra={"security": []},
)
def ping() -> None:
    """Answers that the application is alive."""
