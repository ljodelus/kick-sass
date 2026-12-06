# SPDX-License-Identifier: Apache-2.0
# Generated from contracts/openapi.yaml. Do not edit: run "npm run --prefix contracts generate".

from datetime import date, timedelta
from typing import Annotated

from pydantic import AnyUrl, AwareDatetime, BaseModel, ConfigDict, Field, RootModel


class ProblemFieldError1(BaseModel):
    """
    One invalid member of the request body (`pointer`) or one invalid parameter (`parameter`).
    """

    pointer: Annotated[str, Field(examples=['/email'], max_length=200)]
    """
    JSON Pointer (RFC 6901) to the invalid member of the request body.
    """
    parameter: Annotated[str | None, Field(examples=['limit'], max_length=100)] = None
    """
    Name of the invalid query, path or header parameter.
    """
    code: Annotated[
        str, Field(examples=['EMAIL_INVALID'], pattern='^[A-Z][A-Z0-9_]{2,63}$')
    ]
    """
    Stable code of the validation rule.
    """


class ProblemFieldError2(BaseModel):
    """
    One invalid member of the request body (`pointer`) or one invalid parameter (`parameter`).
    """

    pointer: Annotated[str | None, Field(examples=['/email'], max_length=200)] = None
    """
    JSON Pointer (RFC 6901) to the invalid member of the request body.
    """
    parameter: Annotated[str, Field(examples=['limit'], max_length=100)]
    """
    Name of the invalid query, path or header parameter.
    """
    code: Annotated[
        str, Field(examples=['EMAIL_INVALID'], pattern='^[A-Z][A-Z0-9_]{2,63}$')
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
        str, Field(examples=['1250.00'], pattern='^-?[0-9]{1,15}(\\.[0-9]{1,4})?$')
    ]
    """
    Decimal amount, with a dot as decimal separator.
    """
    currency: Annotated[str, Field(examples=['EUR', 'XOF'], pattern='^[A-Z]{3}$')]
    """
    ISO 4217 currency code.
    """


class Instant(RootModel[AwareDatetime]):
    root: Annotated[AwareDatetime, Field(examples=['2026-11-20T08:30:00Z'])]
    """
    Instant in UTC (RFC 3339), always with the suffix `Z`.
    """


class Duration(RootModel[timedelta]):
    root: Annotated[timedelta, Field(examples=['PT30M'])]
    """
    ISO 8601 duration.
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
    type: Annotated[AnyUrl, Field(examples=['urn:kicksaas:problem:validation-failed'])]
    """
    URI of the problem type, independent of the deployment: `urn:kicksaas:problem:` followed by the `code` in lower case, words separated by hyphens.

    """
    title: Annotated[str, Field(examples=['Validation failed'], max_length=200)]
    """
    Short, human-readable summary of the problem type.
    """
    status: Annotated[int, Field(examples=[422], ge=400, le=599)]
    """
    HTTP status code.
    """
    code: Annotated[
        str, Field(examples=['VALIDATION_FAILED'], pattern='^[A-Z][A-Z0-9_]{2,63}$')
    ]
    """
    Stable error code, identical in both backends.
    """
    detail: Annotated[str | None, Field(max_length=1000)] = None
    """
    Human-readable explanation of this occurrence.
    """
    instance: Annotated[str | None, Field(max_length=2048)] = None
    """
    URI reference identifying this occurrence.
    """
    correlation_id: Annotated[
        str,
        Field(
            examples=['4bf92f3577b34da6a3ce929d0e0e4736'],
            pattern='^(?!0{32})[0-9a-f]{32}$',
        ),
    ]
    """
    Correlation identifier, always present: the W3C Trace Context trace-id of the request at the origin. The API starts a new trace at its entry for callers it does not trust, so a client never chooses this identifier. Shown to the user so that support can find the logs and traces.

    """
    errors: Annotated[
        list[ProblemFieldError1 | ProblemFieldError2] | None, Field(max_length=100)
    ] = None
    """
    Invalid members or parameters of the request, for validation errors.
    """
