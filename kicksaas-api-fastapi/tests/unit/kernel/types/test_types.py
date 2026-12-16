# SPDX-License-Identifier: Apache-2.0
import pytest

from kicksaas.kernel.types import WHITE_SPACE, ModuleName, strip_white_space


@pytest.mark.parametrize("name", ["crm", "a", "audit_log", "x" + "1" * 62])
def test_accepts_a_module_name(name: str) -> None:
    assert ModuleName(name).value == name


@pytest.mark.parametrize("name", ["", "Crm", "1crm", "_crm", "crm-x", "crm ", "x" + "1" * 63])
def test_refuses_what_is_not_a_module_name(name: str) -> None:
    with pytest.raises(ValueError, match="Not a module name"):
        ModuleName(name)


def test_white_space_is_the_unicode_property() -> None:
    expected = [*range(0x09, 0x0E), 0x20, 0x85, 0xA0, 0x1680, *range(0x2000, 0x200B)]
    expected += [0x2028, 0x2029, 0x202F, 0x205F, 0x3000]

    assert sorted(map(ord, WHITE_SPACE)) == expected


@pytest.mark.parametrize("space", list(WHITE_SPACE))
def test_strips_each_unicode_white_space(space: str) -> None:
    assert strip_white_space(f"{space}note{space}") == "note"


@pytest.mark.parametrize("other", ["\u001c", "\u001f", "\u200b", "\ufeff"])
def test_keeps_what_unicode_does_not_call_white_space(other: str) -> None:
    assert strip_white_space(f"{other}note{other}") == f"{other}note{other}"


@pytest.mark.parametrize("text", ["", " ", "\u00a0\u3000"])
def test_strips_a_blank_text_to_nothing(text: str) -> None:
    assert strip_white_space(text) == ""


@pytest.mark.parametrize("text", ["a b", "a\u00a0b"])
def test_keeps_the_white_space_inside(text: str) -> None:
    assert strip_white_space(text) == text
