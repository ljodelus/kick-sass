# SPDX-License-Identifier: Apache-2.0
import pytest

from kicksaas.kernel.types import ModuleName


@pytest.mark.parametrize("name", ["crm", "a", "audit_log", "x" + "1" * 62])
def test_accepts_a_module_name(name: str) -> None:
    assert ModuleName(name).value == name


@pytest.mark.parametrize("name", ["", "Crm", "1crm", "_crm", "crm-x", "crm ", "x" + "1" * 63])
def test_refuses_what_is_not_a_module_name(name: str) -> None:
    with pytest.raises(ValueError, match="Not a module name"):
        ModuleName(name)
