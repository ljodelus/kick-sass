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
not `python3` or `python`). The tools that are not npm packages are downloaded once into
`contracts/.tools/` (ignored by Git) and refused unless their SHA-256 is the pinned one.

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

## Files

| File | Role |
|---|---|
| `generate.mjs` | Single command: runs the generators, adds the licence headers, replaces each `generated` folder |
| `tools.mjs`, `tools.json`, `requirements.txt` | Pinned tools and their installation, checked by SHA-256 (Python: `--require-hashes`) |
| `spring.yaml`, `templates/spring/` | openapi-generator options; one template override (no `@Email`, no `@Pattern` on a date) |
| `pydantic.yaml` | datamodel-code-generator options; requests are closed by the contract (`additionalProperties: false`) |
| `hey-api.mjs` | The three TypeScript jobs |
| `fastapi/spec.py`, `fastapi/compare.mjs` | Comparison of the FastAPI routes with the contract |
| `tests/` | Sample operations, comparison test applications, `run.mjs` |

The format of an email address is checked by the domain, the same way in both backends: the generated
models keep the string and its maximum length.

## FastAPI comparison

The FastAPI routes are written by hand on the generated models. Their specification must be equal to
the contract, with no tolerance:

```bash
node contracts/generators/fastapi/compare.mjs --app <module>:<application> --path <import folder>
```

`spec.py` takes the specification of the routes (`get_openapi(routes=…)`) and removes only the
differences of form listed in its docstring (FastAPI's own 422 response, `anyOf` with `null`, what
routes do not write). Then oasdiff must find no difference, documentation aside. The test
applications in `tests/fastapi/` show how a route declares its errors, headers and public access.

## Upgrading a generator

Change its pin (`tools.json`, `requirements.txt` or `package.json`), regenerate, read the diff of the
generated folders, and run `test:generators`. For openapi-generator, first compare the template
override with the new version of `JavaSpring/beanValidationCore.mustache`.
