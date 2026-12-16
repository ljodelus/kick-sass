# kicksaas-api-fastapi

Python 3.14 / FastAPI backend of KickSaaS: a modular monolith that implements the shared API contract (`contracts/openapi.yaml`), with the same behaviour as the Spring backend.

## Layout

- `kicksaas.kernel`: technical core shared by every module (types, ports, identifiers, API documentation). It imports no module.
- `kicksaas.bootstrap`: composition root; the only code that wires the core and the modules together.
- `kicksaas.modules.example`: reference module that shows the layers of a module (`domain`, `application`, `infrastructure`, `interfaces`, `api`) on one small aggregate. It has no route, table or event in the contract.
- `kicksaas.generated`: models and a copy of the contract, generated from `contracts/` (`npm run --prefix ../contracts generate`); never edited by hand.

## Build and test

Requires [uv](https://docs.astral.sh/uv/) 0.13.8; it installs Python 3.14 and the locked dependencies.

```bash
uv sync --locked
uv run ruff format --check src tests && uv run ruff check src tests
uv run mypy
uv run lint-imports
uv run coverage run -m pytest && uv run coverage combine && uv run coverage report
```

## Run

```bash
KICKSAAS_API_DOCS_IDENTITY_PROVIDER_URL=https://id.example.org uv run uvicorn kicksaas.bootstrap.main:create_app --factory
```

`/openapi.yaml` serves the contract, with the identity provider URL set above; Swagger UI shows it at `/docs`. Set `KICKSAAS_API_DOCS_ENABLED=false` to serve neither.
