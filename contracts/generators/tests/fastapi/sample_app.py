# SPDX-License-Identifier: Apache-2.0
"""Trial application of the FastAPI comparison: routes written by hand for the sample operations.

It runs on the models generated from the sample contract (tests/sample.yaml); its specification must
be equal to that contract. It answers nothing: only its routes and their declarations matter.
"""

from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import FastAPI, Header, Path, Query, Response, Security, status
from fastapi.security import OpenIdConnect
from kicksaas.generated.http.models import Contact, ContactCreate, ContactPage, ContactUpdate, DemoSignup, Problem

_RETRY_AFTER = {"Retry-After": {"schema": {"type": "integer", "minimum": 0, "maximum": 86400}}}
_ETAG = {"ETag": {"schema": {"type": "string", "maxLength": 128}}}
_LOCATION = {"Location": {"schema": {"type": "string", "format": "uri-reference", "maxLength": 2048}}}
_ERROR_HEADERS: dict[int, dict[str, Any]] = {
    status.HTTP_401_UNAUTHORIZED: {"WWW-Authenticate": {"schema": {"type": "string", "maxLength": 1024}}},
    status.HTTP_429_TOO_MANY_REQUESTS: _RETRY_AFTER,
    status.HTTP_503_SERVICE_UNAVAILABLE: _RETRY_AFTER,
}

app_security = OpenIdConnect(
    openIdConnectUrl="https://auth.example.com/realms/workspace/.well-known/openid-configuration",
    scheme_name="app",
    auto_error=False,
)

OrganizationId = Annotated[UUID, Header(alias="Organization-Id")]
IdempotencyKey = Annotated[UUID, Header(alias="Idempotency-Key")]
IfMatch = Annotated[str, Header(alias="If-Match", max_length=128)]
ContactId = Annotated[UUID, Path()]
Caller = Annotated[str | None, Security(app_security)]


def _errors(*codes: int) -> dict[int | str, dict[str, Any]]:
    """Declares the shared error responses: a Problem, as application/problem+json."""
    return {
        code: {
            "model": Problem,
            "content": {"application/problem+json": {"schema": {"$ref": "#/components/schemas/Problem"}}},
            **({"headers": _ERROR_HEADERS[code]} if code in _ERROR_HEADERS else {}),
        }
        for code in codes
    }


api = FastAPI(separate_input_output_schemas=False)


@api.get(
    "/v1/app/contacts",
    tags=["crm"],
    operation_id="listContacts",
    response_model=ContactPage,
    responses=_errors(400, 401, 403, 429, 503),
)
def list_contacts(  # noqa: PLR0913
    _caller: Caller,
    organization_id: OrganizationId,
    cursor: Annotated[str | None, Query(max_length=512)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query(min_length=1, max_length=200)] = None,
    sort: Annotated[Literal["created_at", "-created_at"], Query()] = "-created_at",
) -> Any:
    """Lists contacts."""
    raise NotImplementedError


@api.post(
    "/v1/app/contacts",
    tags=["crm"],
    operation_id="createContact",
    status_code=status.HTTP_201_CREATED,
    response_model=Contact,
    responses={201: {"headers": {**_LOCATION, **_ETAG}}, **_errors(400, 401, 403, 409, 422, 429, 503)},
)
def create_contact(
    _caller: Caller, organization_id: OrganizationId, idempotency_key: IdempotencyKey, body: ContactCreate
) -> Any:
    """Creates a contact."""
    raise NotImplementedError


@api.get(
    "/v1/app/contacts/{contact_id}",
    tags=["crm"],
    operation_id="getContact",
    response_model=Contact,
    responses={200: {"headers": _ETAG}, **_errors(400, 401, 403, 404, 429, 503)},
)
def get_contact(_caller: Caller, organization_id: OrganizationId, contact_id: ContactId) -> Any:
    """Gets a contact."""
    raise NotImplementedError


@api.patch(
    "/v1/app/contacts/{contact_id}",
    tags=["crm"],
    operation_id="updateContact",
    response_model=Contact,
    responses={200: {"headers": _ETAG}, **_errors(400, 401, 403, 404, 409, 422, 429, 503)},
)
def update_contact(
    _caller: Caller, organization_id: OrganizationId, if_match: IfMatch, contact_id: ContactId, body: ContactUpdate
) -> Any:
    """Updates a contact."""
    raise NotImplementedError


@api.post(
    "/v1/public/demo/signups",
    tags=["demo"],
    operation_id="signUpForDemo",
    status_code=status.HTTP_202_ACCEPTED,
    response_class=Response,
    responses=_errors(400, 409, 422, 429, 503),
    openapi_extra={"security": []},
)
def sign_up_for_demo(idempotency_key: IdempotencyKey, body: DemoSignup) -> None:
    """Signs up for the demonstration."""
    raise NotImplementedError
