# SPDX-License-Identifier: Apache-2.0
"""Writes the OpenAPI specification of the routes of a FastAPI application, normalized for comparison.

The routes of the FastAPI backend are written by hand on generated models; their specification must
be equal to the contract. FastAPI writes some things differently from the contract without changing
their meaning; this script removes only those differences:

- what routes do not write comes from the contract: info, servers, tags, the default security, the
  security schemes, and the reusable parameters, headers, responses, request bodies and examples
  (FastAPI writes them inline, where oasdiff compares them with the resolved references);
- a schema of the contract that no route uses is added (FastAPI writes only the schemas it uses);
- the default 422 response of FastAPI is removed: the backend answers validation errors with its
  own handler (RFC 9457), declared on each route like the other errors;
- an error response gets its schema under "application/json" too, as FastAPI gives an additional
  response the media type of the route: that copy is removed when it repeats, with the same schema,
  the "application/problem+json" content the route declares;
- "anyOf: [T, null]", where T has a type, becomes "type: [T, 'null']" in a schema, and T alone for
  an optional parameter (an absent parameter is not a null one); "default: null" is removed;
- every operation states its security, the default one when it has none, in the specification and
  in the copy of the contract it is compared with (FastAPI states it on each operation);
- the formats checked by the domain (email, uri, uri-reference, duration) are removed from both
  documents: the generated models keep these values as strings, with their pattern and length.

Anything else is left as FastAPI wrote it, so that oasdiff reports every remaining difference.

Usage: python -I spec.py <contract.json> <module>:<application> <spec.json> <copy.json> [<import path>...]
Reads the contract in JSON (compare.mjs converts it), writes the normalized specification and the
copy of the contract. Runs with the interpreter of the backend: it needs only FastAPI.
"""

import importlib
import json
import sys
from pathlib import Path
from typing import Any

from fastapi.openapi.utils import get_openapi

_FROM_CONTRACT = ("info", "servers", "tags", "security")
_REUSABLE_COMPONENTS = ("parameters", "headers", "responses", "requestBodies", "examples", "securitySchemes")
_VALIDATION_ERROR_SCHEMAS = ("HTTPValidationError", "ValidationError")
_VALIDATION_ERROR_REF = "#/components/schemas/HTTPValidationError"
_NULL = {"type": "null"}
_METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
_DOMAIN_FORMATS = ("email", "uri", "uri-reference", "duration")


def _load_application(target: str, import_paths: list[str]) -> Any:
    module_name, _, attribute = target.partition(":")
    sys.path[:0] = import_paths
    return getattr(importlib.import_module(module_name), attribute)


def _collapse_null(node: Any, *, keep_null: bool) -> Any:
    """Rewrites "anyOf: [T, null]" as T, nullable when keep_null; removes "default: null"."""
    if isinstance(node, list):
        return [_collapse_null(item, keep_null=True) for item in node]
    if not isinstance(node, dict):
        return node
    node = {key: _collapse_null(value, keep_null=True) for key, value in node.items()}
    if "default" in node and node["default"] is None:
        del node["default"]
    branches = node.get("anyOf")
    if isinstance(branches, list) and len(branches) == 2 and _NULL in branches:  # noqa: PLR2004
        other = next(branch for branch in branches if branch != _NULL)
        if isinstance(other.get("type"), str):
            merged = {key: value for key, value in node.items() if key != "anyOf"}
            merged.update(other)
            if keep_null:
                merged["type"] = [other["type"], "null"]
            return merged
    return node


def _normalize_operation(operation: dict[str, Any]) -> None:
    responses = operation.get("responses", {})
    content = responses.get("422", {}).get("content", {})
    if content.get("application/json", {}).get("schema", {}).get("$ref") == _VALIDATION_ERROR_REF:
        del responses["422"]
    for code, response in responses.items():
        content = response.get("content", {})
        repeated = set(content) == {"application/json", "application/problem+json"}
        if code[0] in "45" and repeated and content["application/json"] == content["application/problem+json"]:
            del content["application/json"]
    for parameter in operation.get("parameters", []):
        if "schema" in parameter:
            parameter["schema"] = _collapse_null(parameter["schema"], keep_null=parameter.get("required", False))
    if "requestBody" in operation:
        operation["requestBody"] = _collapse_null(operation["requestBody"], keep_null=True)
    operation["responses"] = _collapse_null(responses, keep_null=True)


def without_domain_formats(node: Any) -> Any:
    """Removes the formats checked by the domain from every string schema."""
    if isinstance(node, list):
        return [without_domain_formats(item) for item in node]
    if not isinstance(node, dict):
        return node
    return {
        key: without_domain_formats(value)
        for key, value in node.items()
        if not (key == "format" and value in _DOMAIN_FORMATS and node.get("type") in ("string", ["string", "null"]))
    }


def with_effective_security(document: dict[str, Any]) -> dict[str, Any]:
    """States on every operation the security it has, the default one of the document if none."""
    for path_item in document.get("paths", {}).values():
        for method, operation in path_item.items():
            if method in _METHODS and "security" not in operation:
                operation["security"] = document.get("security", [])
    return document


def normalize(spec: dict[str, Any], contract: dict[str, Any]) -> dict[str, Any]:
    """Returns the specification of the routes without the differences of form listed above."""
    spec["openapi"] = contract["openapi"]
    for key in _FROM_CONTRACT:
        if key in contract:
            spec[key] = contract[key]
    for path_item in spec.get("paths", {}).values():
        for operation in path_item.values():
            _normalize_operation(operation)
    components = spec.setdefault("components", {})
    contract_components = contract.get("components", {})
    for key in _REUSABLE_COMPONENTS:
        if key in contract_components:
            components[key] = contract_components[key]
    schemas = {
        name: _collapse_null(schema, keep_null=True)
        for name, schema in components.get("schemas", {}).items()
        if name not in _VALIDATION_ERROR_SCHEMAS
    }
    for name, schema in contract_components.get("schemas", {}).items():
        schemas.setdefault(name, schema)
    components["schemas"] = schemas
    return with_effective_security(spec)


def main(arguments: list[str]) -> None:
    """Writes the normalized specification of the application named on the command line."""
    contract_file, target, output, contract_output, *import_paths = arguments
    contract = json.loads(Path(contract_file).read_text(encoding="utf-8"))
    application = _load_application(target, import_paths)
    spec = get_openapi(
        title=contract["info"]["title"],
        version=contract["info"]["version"],
        routes=application.routes,
        separate_input_output_schemas=application.separate_input_output_schemas,
    )
    Path(output).write_text(json.dumps(without_domain_formats(normalize(spec, contract)), indent=2, sort_keys=True), encoding="utf-8")
    copy = without_domain_formats(with_effective_security(json.loads(Path(contract_file).read_text(encoding="utf-8"))))
    Path(contract_output).write_text(json.dumps(copy, indent=2, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
