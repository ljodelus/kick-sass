# SPDX-License-Identifier: Apache-2.0
# Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".

from datetime import date
from typing import Annotated

from pydantic import (
    MISSING,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    StrictInt,
    StrictStr,
)


class ProblemFieldError(BaseModel):
    """
    One invalid member of the request body (`pointer`) or one invalid parameter (`parameter`): exactly one of the two is present.

    """

    pointer: Annotated[
        StrictStr | MISSING, Field(examples=['/email'], max_length=200)
    ] = MISSING
    """
    JSON Pointer (RFC 6901) to the invalid member of the request body.
    """
    parameter: Annotated[
        StrictStr | MISSING, Field(examples=['limit'], max_length=100)
    ] = MISSING
    """
    Name of the invalid query, path or header parameter.
    """
    code: Annotated[
        StrictStr, Field(examples=['EMAIL_INVALID'], pattern='^[A-Z][A-Z0-9_]{2,63}$')
    ]
    """
    Stable code of the validation rule.
    """


class Money(BaseModel):
    """
    Monetary amount with an explicit currency. Never a floating-point number. The scale never exceeds the precision of the currency; rounding happens only where the contract says so.

    """

    model_config = ConfigDict(
        extra='forbid',
    )
    amount: Annotated[
        StrictStr,
        Field(examples=['1250.00'], pattern='^-?[0-9]{1,15}(\\.[0-9]{1,4})?$'),
    ]
    """
    Decimal amount, with a dot as decimal separator.
    """
    currency: Annotated[StrictStr, Field(examples=['EUR', 'XOF'], pattern='^[A-Z]{3}$')]
    """
    ISO 4217 currency code.
    """


class Instant(RootModel[AwareDatetime]):
    root: Annotated[AwareDatetime, Field(examples=['2026-11-20T08:30:00Z'])]
    """
    Instant (RFC 3339). The API always writes it in UTC, with the suffix `Z`; it reads any offset.

    """


class Duration(RootModel[StrictStr]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: Annotated[
        StrictStr,
        Field(
            examples=['PT30M'],
            max_length=64,
            pattern='^P(?!$)([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T(?=[0-9])([0-9]+H)?([0-9]+M)?([0-9]+([.][0-9]+)?S)?)?$',
        ),
    ]
    """
    ISO 8601 duration, read as a string by both backends and converted by the domain.
    """


class Period(BaseModel):
    """
    Range of calendar dates; `end` is included and never before `start`.
    """

    model_config = ConfigDict(
        extra='forbid',
    )
    start: Annotated[date, Field(examples=['2026-11-20'])]
    """
    Calendar date without time zone (`YYYY-MM-DD`); never an instant.
    """
    end: Annotated[date, Field(examples=['2026-11-20'])]
    """
    Calendar date without time zone (`YYYY-MM-DD`); never an instant.
    """


class Problem(BaseModel):
    """
    Error response (RFC 9457), served as `application/problem+json`. The `code` is stable and documented by each operation; clients translate it. No technical trace is ever returned.

    """

    model_config = ConfigDict(
        regex_engine="python-re",
    )
    type: Annotated[
        StrictStr,
        Field(
            examples=['urn:kicksaas:problem:validation-failed'],
            max_length=85,
            pattern='^urn:kicksaas:problem:[a-z][a-z0-9-]{2,63}$',
        ),
    ]
    """
    URI of the problem type, independent of the deployment: `urn:kicksaas:problem:` followed by the `code` in lower case, words separated by hyphens.

    """
    title: Annotated[StrictStr, Field(examples=['Validation failed'], max_length=200)]
    """
    Short, human-readable summary of the problem type.
    """
    status: Annotated[StrictInt, Field(examples=[422], ge=400, le=599)]
    """
    HTTP status code.
    """
    code: Annotated[
        StrictStr,
        Field(examples=['VALIDATION_FAILED'], pattern='^[A-Z][A-Z0-9_]{2,63}$'),
    ]
    """
    Stable error code, identical in both backends.
    """
    detail: Annotated[StrictStr | None | MISSING, Field(max_length=1000)] = MISSING
    """
    Human-readable explanation of this occurrence.
    """
    instance: Annotated[StrictStr | None | MISSING, Field(max_length=2048)] = MISSING
    """
    URI reference identifying this occurrence.
    """
    correlation_id: Annotated[
        StrictStr,
        Field(
            examples=['4bf92f3577b34da6a3ce929d0e0e4736'],
            pattern='^(?!0{32})[0-9a-f]{32}$',
        ),
    ]
    """
    Correlation identifier, always present: the W3C Trace Context trace-id of the request at the origin. The API starts a new trace at its entry for callers it does not trust, so a client never chooses this identifier. Shown to the user so that support can find the logs and traces.

    """
    errors: Annotated[list[ProblemFieldError] | MISSING, Field(max_length=100)] = (
        MISSING
    )
    """
    Invalid members or parameters of the request, for validation errors.
    """
