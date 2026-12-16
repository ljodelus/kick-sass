# SPDX-License-Identifier: Apache-2.0
from pathlib import Path

from kicksaas.kernel.apidoc.contract import PLACEHOLDER, ContractDocument

IDENTITY_PROVIDER = "https://id.test.example.org"
CONTRACT = Path(__file__).parents[5] / "contracts" / "openapi.yaml"


def test_serves_the_contract_with_the_configured_identity_provider() -> None:
    contract = CONTRACT.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip() + "\n"

    document = ContractDocument.load(IDENTITY_PROVIDER)

    assert PLACEHOLDER in contract
    assert document.text == contract.replace(PLACEHOLDER, IDENTITY_PROVIDER)
    assert PLACEHOLDER not in document.text
