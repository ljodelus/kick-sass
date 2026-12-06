# Code generation

Everything that depends on the HTTP contract is generated from `contracts/openapi.yaml` by one
command, and the generated folders are committed. Never edit a generated file: change the contract
or the configuration here, then regenerate.

```bash
npm ci --prefix contracts
npm run --prefix contracts generate          # installs the missing tools, then generates everything
npm run --prefix contracts test:generators
```

Requirements: Node 24, Java 25 (openapi-generator) and Python 3.14 (set `KICKSAAS_PYTHON` if it is
not `python3` or `python`). Only the tools of the chosen generators are installed
(`--only angular,react` needs neither Java nor Python). The tools that are not npm packages are
downloaded once into `contracts/.tools/` (ignored by Git) and refused unless their SHA-256 is the
pinned one.

## Generated folders

| Folder | Content | Generator |
|---|---|---|
| `kicksaas-api-spring/src/main/java/com/afrixsolution/kicksaas/generated/` | Controller interfaces (one per tag) and DTOs (records) | openapi-generator, `spring.yaml` |
| `kicksaas-api-fastapi/src/kicksaas/generated/` | Pydantic v2 models; the routes are written by hand | datamodel-code-generator, `pydantic.yaml` |
| `kicksaas-web-angular/projects/shared/src/api/generated/` | Angular client: `httpResource` for reads, SDK for writes | Hey API, `hey-api.mjs` |
| `kicksaas-web-react/packages/shared/src/api/generated/` | Fetch client, SDK and TanStack Query options | Hey API, `hey-api.mjs` |
| `acceptance/src/clients/generated/` | Fetch client of the acceptance suite | Hey API, `hey-api.mjs` |

Every client throws on an error response (`throwOnError: true`). Each front turns it into its typed
`ProblemError` in an interceptor, outside the generated code.

The `client/` and `core/` folders of each TypeScript client are the runtime of Hey API, copied as it
is: these files keep the MIT licence of Hey API (header `SPDX-License-Identifier: MIT`, text in
`LICENSES/MIT.txt`) and start with `// @ts-nocheck`, as they do not compile with every strict option
of TypeScript; the code generated from the contract is type-checked as usual.

## Rules the generated code follows in both backends

- **Closed requests**: a request body with `additionalProperties: false` refuses unknown properties.
- **Absent or null**: an optional property that is not nullable may be absent, never `null`.
  Pydantic marks absence with `MISSING` (outside `model_fields_set` and `model_dump`) and refuses
  `null`. Spring marks the record component `@NullRejected`; the backend's JSON mapper refuses an
  explicit `null` on it, and an absent property stays `null`.
- **No coercion**: a string is not read as a number or a boolean, nor the reverse (Pydantic strict
  types; the same setting goes into the Spring JSON mapper).
- **Formats checked by the domain**: `email`, `uri`, `uri-reference` and `duration` stay strings in
  the generated models, with their pattern and maximum length; the domain checks them the same way
  in both backends.
- **Lists**: an absent list stays `null` in a Spring record, so that a required list is refused.

## Files

| File | Role |
|---|---|
| `generate.mjs` | Single command: runs the generators, adds the licence headers, replaces each `generated` folder |
| `tools.mjs`, `tools.json`, `requirements.txt` | Pinned tools and their installation, checked by SHA-256 (Python: `--require-hashes`) |
| `spring.yaml`, `templates/spring/` | openapi-generator options; two template overrides, each a copy of the pinned original with the changes listed in its header |
| `pydantic.yaml` | datamodel-code-generator options |
| `hey-api.mjs` | The three TypeScript jobs; no post-processor runs |
| `fastapi/spec.py`, `fastapi/compare.mjs` | Comparison of the FastAPI routes with the contract |
| `tests/` | Sample operations, comparison test applications, `run.mjs` |

## FastAPI comparison

The FastAPI routes are written by hand on the generated models. Their specification must be equal to
the contract, with no tolerance:

```bash
node contracts/generators/fastapi/compare.mjs --app <module>:<application> --path <import folder> \
  --python <interpreter of the backend environment>
```

`spec.py` imports the application, so it runs with the interpreter of the backend, whose environment
holds the application's dependencies; it needs only FastAPI. Without `--python`, the environment of
the generators is used, as for the test applications. `spec.py` takes the specification of the
routes (`get_openapi(routes=…)`) and removes only the differences of form listed in its docstring
(FastAPI's own 422 response, `anyOf` with `null`, what routes do not write, the formats checked by the
domain). Then oasdiff must find no difference, documentation aside. The test applications in
`tests/fastapi/` show how a route declares its errors, headers and public access; the sample
application is equal to the sample contract.

## Upgrading a generator

Change its pin (`tools.json`, `requirements.txt` or `package.json`), regenerate, read the diff of the
generated folders, and run `test:generators`. For openapi-generator, the test compares each template
override with the original of the pinned version: copy the new original again and reapply the
changes listed in its header and in `tests/run.mjs`.
