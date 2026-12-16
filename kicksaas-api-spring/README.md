# kicksaas-api-spring

Java 25 / Spring Boot 4 backend of KickSaaS: a modular monolith that implements the shared API contract (`contracts/openapi.yaml`), with the same behaviour as the FastAPI backend.

## Layout

- `kernel`: technical core shared by every module (types, ports, identifiers, JSON rules, API documentation). It imports no module.
- `bootstrap`: composition root; the only code that wires the core and the modules together.
- `example`: reference module that shows the layers of a module (`domain`, `application`, `infrastructure`, `interfaces`, `api`) on one small aggregate. It has no route, table or event in the contract.
- `generated`: code generated from the contract (`npm run --prefix ../contracts generate`); never edited by hand.

## Build and test

Requires a JDK 25; Maven comes with the wrapper.

```bash
./mvnw verify                 # compile (Error Prone, NullAway), unit and architecture tests, coverage, format check
./mvnw -Pintegration verify   # adds the integration tests (*IT)
./mvnw spotless:apply         # format the sources
```

## Run

```bash
KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL=https://id.example.org ./mvnw spring-boot:run
```

`/openapi.yaml` serves the contract, with the identity provider URL set above; Swagger UI shows it at `/docs`. Set `KICKSAAS_API_DOCS_ENABLED=false` to serve neither.
