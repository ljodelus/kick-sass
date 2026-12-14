# contracts

Single source of everything shared between the backends and the fronts. Code that depends on it (controllers, models, clients) is generated from it, never written by hand.

| Path | Content |
|---|---|
| `openapi.yaml` | HTTP API (OpenAPI 3.1): shared conventions and, per module tag, its operations |
| `modules.yaml` | Modules of the backends: level, module APIs they may call, views they publish and read ([schema](schemas/modules.schema.json)) |
| `surfaces.yaml` | API surfaces: route prefix, token issuer and audience ([schema](schemas/surfaces.schema.json)) |
| `events/` | Events and asynchronous commands (AsyncAPI 3.1): `envelope.json`, one document per module from `_template.yaml`, `translators.yaml` ([schema](schemas/translators.schema.json)) |
| `COMPATIBILITY.md` | What may change within a version, deprecation, event versions |
| `.spectral.yaml` | Style and project rules of the API and events, checked on every change |
| `.spectral-modules.yaml`, `spectral-functions/` | Rules of `modules.yaml` and the functions of the project rules |
| `spectral-tests/` | Conforming and faulty documents that test every project rule |
| `schemas/` | JSON schemas of the shared files |
| `generators/` | Code generation: configuration and pins of the generators, single command, FastAPI comparison ([details](generators/README.md)) |

Still to come: jobs, authorization, audit, retention, resilience, telemetry, secrets, templates, AI prompts and tool definitions (`ai/`), container images (`images.yaml`) and reference cases.

## Check

```bash
npm ci --prefix contracts          # install scripts are disabled by contracts/.npmrc
npm run --prefix contracts lint
npm run --prefix contracts test:rules
```

## Generate

Controllers, models and clients are generated from `openapi.yaml`, never written by hand. After any
change of the contract, regenerate and commit the generated folders with it:

```bash
npm run --prefix contracts generate          # all generated folders, see generators/README.md
npm run --prefix contracts test:generators   # form of the output, FastAPI comparison, folders up to date
```
