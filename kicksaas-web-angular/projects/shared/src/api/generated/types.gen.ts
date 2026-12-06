// SPDX-License-Identifier: Apache-2.0
// Generated from contracts/openapi.yaml by Hey API. Do not edit: run "npm run --prefix contracts generate".

export type ClientOptions = {
    baseUrl: `${string}://${string}` | (string & {});
};

/**
 * Error response (RFC 9457), served as `application/problem+json`. The `code` is stable and documented by each operation; clients translate it. No technical trace is ever returned.
 *
 */
export type Problem = {
    /**
     * URI of the problem type, independent of the deployment: `urn:kicksaas:problem:` followed by the `code` in lower case, words separated by hyphens.
     *
     */
    type: string;
    /**
     * Short, human-readable summary of the problem type.
     */
    title: string;
    /**
     * HTTP status code.
     */
    status: number;
    /**
     * Stable error code, identical in both backends.
     */
    code: string;
    /**
     * Human-readable explanation of this occurrence.
     */
    detail?: string | null;
    /**
     * URI reference identifying this occurrence.
     */
    instance?: string | null;
    /**
     * Correlation identifier, always present: the W3C Trace Context trace-id of the request at the origin. The API starts a new trace at its entry for callers it does not trust, so a client never chooses this identifier. Shown to the user so that support can find the logs and traces.
     *
     */
    correlation_id: string;
    /**
     * Invalid members or parameters of the request, for validation errors.
     */
    errors?: Array<ProblemFieldError>;
};

/**
 * One invalid member of the request body (`pointer`) or one invalid parameter (`parameter`): exactly one of the two is present.
 *
 */
export type ProblemFieldError = {
    /**
     * JSON Pointer (RFC 6901) to the invalid member of the request body.
     */
    pointer?: string;
    /**
     * Name of the invalid query, path or header parameter.
     */
    parameter?: string;
    /**
     * Stable code of the validation rule.
     */
    code: string;
};

/**
 * Monetary amount with an explicit currency. Never a floating-point number. The scale never exceeds the precision of the currency; rounding happens only where the contract says so.
 *
 */
export type Money = {
    /**
     * Decimal amount, with a dot as decimal separator.
     */
    amount: string;
    /**
     * ISO 4217 currency code.
     */
    currency: string;
};

/**
 * Instant (RFC 3339). The API always writes it in UTC, with the suffix `Z`; it reads any offset.
 *
 */
export type Instant = string;

/**
 * Calendar date without time zone (`YYYY-MM-DD`); never an instant.
 */
export type CalendarDate = string;

/**
 * ISO 8601 duration, read as a string by both backends and converted by the domain.
 */
export type Duration = string;

/**
 * Range of calendar dates; `end` is included and never before `start`.
 */
export type Period = {
    start: CalendarDate;
    end: CalendarDate;
};

/**
 * Active organization of the caller. The backend checks that the caller is a member of it; a mismatch is refused. Required on every organization operation of the `app` and `portal` surfaces; never accepted on the public API.
 *
 */
export type OrganizationHeader = string;

/**
 * Client-generated UUID, one per user intention, reused only when the same body is sent again. Scope: organization, account and operation. Kept 24 hours. A replay returns the stored response; a key still being processed returns 409 `IDEMPOTENCY_KEY_IN_USE`; the same key with a different body returns 422 `IDEMPOTENCY_KEY_REUSED`.
 *
 */
export type IdempotencyKey = string;

/**
 * Entity tag of the version being modified, as returned in `ETag`. A stale tag returns 409 `VERSION_CONFLICT`.
 */
export type IfMatch = string;

/**
 * Opaque cursor returned as `next_cursor` by the previous page. Absent for the first page.
 */
export type Cursor = string;

/**
 * Maximum number of items in the page.
 */
export type Limit = number;

/**
 * Full-text search, on the fields documented by each operation.
 */
export type Query = string;
