# SPDX-License-Identifier: Apache-2.0
"""Rules on the source that Ruff and import-linter do not check."""

import ast
import io
import re
import tokenize
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
SOURCES = sorted(
    path
    for folder in ("src", "tests")
    for path in (ROOT / folder).rglob("*.py")
    if "generated" not in path.parts
)
DOMAINS = sorted((ROOT / "src" / "kicksaas" / "modules").glob("*/domain/**/*.py"))

TODO = re.compile(r"#\s*(TODO|FIXME|XXX)\b")
TODO_FORM = re.compile(r"# TODO\(TK-\d{3,}\): \S")

# Time and randomness come from injected ports in the domain (clock, identifier generator).
FORBIDDEN_IN_DOMAIN = {
    ("datetime", "now"),
    ("datetime", "today"),
    ("datetime", "utcnow"),
    ("date", "today"),
    ("time", "time"),
    ("time", "time_ns"),
    ("uuid", "uuid1"),
    ("uuid", "uuid4"),
    ("uuid", "uuid7"),
}
FORBIDDEN_NAMES_IN_DOMAIN = {"uuid1", "uuid4", "uuid7", "random", "secrets"}


def _wrong_todos(source: str) -> list[str]:
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return [
        f"{token.start[0]}: {token.string}"
        for token in tokens
        if token.type == tokenize.COMMENT
        and TODO.search(token.string)
        and not TODO_FORM.match(token.string)
    ]


@pytest.mark.parametrize(
    ("comment", "wrong"),
    [
        ("# TODO(TK-000): wire the clock", False),
        ("# TODO: wire the clock", True),
        ("# TODO(alice): wire the clock", True),
        ("# FIXME(TK-000): wire the clock", True),
        ("# todo later", False),
    ],
)
def test_recognizes_the_form_of_a_todo(comment: str, *, wrong: bool) -> None:
    assert bool(_wrong_todos(f"x = 1  {comment}\n")) is wrong


@pytest.mark.parametrize("path", SOURCES, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_every_todo_names_its_ticket(path: Path) -> None:
    assert _wrong_todos(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", DOMAINS, ids=lambda path: path.relative_to(ROOT).as_posix())
def test_the_domain_reads_no_clock_and_no_randomness(path: Path) -> None:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    calls = [
        f"{node.lineno}: {node.value.id}.{node.attr}"
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and (node.value.id, node.attr) in FORBIDDEN_IN_DOMAIN
    ]
    imports = [
        f"{node.lineno}: {alias.name}"
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
        if alias.name in FORBIDDEN_NAMES_IN_DOMAIN
    ]

    assert calls + imports == []


def test_the_rules_see_the_domain() -> None:
    assert DOMAINS
