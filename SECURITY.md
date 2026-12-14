# Security Policy

## Supported versions

KickSaaS has no release yet. Until the first release, only the `main` branch receives security fixes. This section will list the supported releases once they exist.

| Version | Supported |
|---|---|
| `main` branch | Yes |
| Forks and products built on KickSaaS | No: contact their maintainer or operator |

## Reporting a vulnerability

**Do not report security vulnerabilities through public issues, discussions or pull requests.**

Report them privately through GitHub: open the **Security** tab of this repository and select **Report a vulnerability**. Your report stays private between you and the maintainers until an advisory is published.

Please include, as far as you can:

- a description of the vulnerability and its impact;
- the affected component (Spring Boot or FastAPI backend, Angular or React front, API contract, database migrations, Keycloak configuration, infrastructure templates);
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
| Fix of a critical vulnerability | Within 30 days of the report |
| Fix of a high-severity vulnerability | Within 60 days of the report |
| Fix of a medium- or low-severity vulnerability | Within 90 days of the report |

Severity is rated with the Common Vulnerability Scoring System (CVSS). We keep you informed of our progress and may ask you for more details.

## Disclosure policy

We follow coordinated disclosure:

- please keep the vulnerability confidential until a fix is available, or for 90 days after your report, whichever comes first; we can agree on another date together;
- once the fix is available, we publish a GitHub security advisory that describes the vulnerability, the affected code and the fix;
- we credit you in the advisory, unless you prefer to remain anonymous.

## Scope

In scope: the code and configuration in this repository.

Out of scope:

- vulnerabilities in third-party dependencies: report them to their maintainers; tell us if KickSaaS uses the dependency in a way that makes it exploitable;
- forks and products built on KickSaaS and run by others: contact their operator;
- denial-of-service or social-engineering tests, and any test against systems you do not own.
