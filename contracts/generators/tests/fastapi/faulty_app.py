# SPDX-License-Identifier: Apache-2.0
"""Routes of equal_app.py with two faults the comparison must report: a wider bound, a missing error."""

from typing import Annotated, Any

from equal_app import Caller, OrganizationId, create_note, ping
from fastapi import FastAPI, Query
from kicksaas.generated.http.models import NotePage

api = FastAPI()


@api.get("/v1/app/notes", tags=["notes"], operation_id="listNotes", response_model=NotePage)
def list_notes(
    _caller: Caller,
    organization_id: OrganizationId,
    limit: Annotated[int, Query(ge=1, le=500)] = 10,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
) -> Any:
    """Lists notes, with a limit wider than the contract and without its 404 response."""
    raise NotImplementedError


api.post("/v1/app/notes", tags=["notes"], operation_id="createNote", status_code=201)(create_note)
api.get("/v1/public/ping", tags=["notes"], operation_id="ping", status_code=204)(ping)
