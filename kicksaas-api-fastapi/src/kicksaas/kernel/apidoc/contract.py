# SPDX-License-Identifier: Apache-2.0
"""The contract as this backend serves it."""

from importlib.resources import files
from typing import final

__all__ = ["PLACEHOLDER", "ContractDocument"]

PLACEHOLDER = "https://auth.example.com"
"""Placeholder host of the identity provider in the contract."""


@final
class ContractDocument:
    """The file contracts/openapi.yaml, as both backends serve it.

    Unchanged except for two steps that both backends apply alike: line ends normalized to LF with
    one final newline, then the placeholder host of the identity provider replaced by the
    configured one. The generator copies the contract into ``kicksaas.generated``.
    """

    def __init__(self, text: str) -> None:
        """Wraps the text to serve; use `ContractDocument.load`."""
        self._text = text

    @classmethod
    def load(cls, identity_provider_url: str) -> ContractDocument:
        """Loads the copy of the contract and replaces the placeholder host.

        Args:
            identity_provider_url: base URL of the identity provider.

        Returns:
            The document to serve.
        """
        original = files("kicksaas.generated").joinpath("openapi.yaml").read_text(encoding="utf-8")
        normalized = original.replace("\r\n", "\n").rstrip() + "\n"
        return cls(normalized.replace(PLACEHOLDER, identity_provider_url))

    @property
    def text(self) -> str:
        """The text of the document."""
        return self._text
