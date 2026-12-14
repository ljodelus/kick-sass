# Security Policy

## Supported versions

KickSaaS has no release yet. Until the first release, only the `main` branch receives security fixes. This section will list the supported releases once they exist.

| Version | Supported |
|---|---|
| `main` branch | Yes |
| Forks and products built on KickSaaS | No: contact their maintainer or operator |

## Reporting a vulnerability

**Do not report security vulnerabilities through public issues, discussions or pull requests.**

Report them privately through GitHub: open the **Security** tab of this repository and select **Report a vulnerability**, or go directly to the [private reporting form](https://github.com/ljodelus/kick-sass/security/advisories/new). You need a GitHub account. Your report stays private between you and the maintainers until an advisory is published.

Please include, as far as you can:

- a description of the vulnerability and its impact;
- the affected component (Spring Boot or FastAPI backend, Angular or React front end, API contract, database migrations, Keycloak configuration, infrastructure templates);
- the commit you tested;
- the steps to reproduce it, or a proof of concept;
- any mitigation you know of.

Reports may be written in English or French.

## What to expect

These timelines are targets, not guarantees. If we cannot meet one, we will tell you.

| Step | Target |
|---|---|
| Acknowledgement of your report | Within 7 days |
| Initial assessment: validity and severity | Within 14 days of the report |
| Fix for a critical vulnerability | Within 30 days of the report |
| Fix for a high-severity vulnerability | Within 60 days of the report |
| Fix for a medium- or low-severity vulnerability | Within 90 days of the report |

Severity is the Common Vulnerability Scoring System (CVSS) score recorded in the GitHub security advisory, read on the CVSS qualitative scale: critical from 9.0, high from 7.0 to 8.9, medium from 4.0 to 6.9, low below 4.0. We keep you informed of our progress and may ask you for more details.

## Disclosure policy

We follow coordinated disclosure:

- please keep the vulnerability confidential until we publish the security advisory, or for 90 days after your report, whichever comes first; we can agree on another date together;
- fixes are prepared privately and released together with the advisory, which describes the vulnerability, the affected code and the fix;
- we credit you in the advisory, unless you prefer to remain anonymous.

## Scope

In scope: the code and configuration in this repository.

Out of scope:

- vulnerabilities in third-party dependencies: report them to their maintainers; tell us if KickSaaS uses the dependency in a way that makes it exploitable;
- forks and products built on KickSaaS and run by others: contact their operator;
- denial-of-service or social-engineering tests, and any test against systems you do not own.
