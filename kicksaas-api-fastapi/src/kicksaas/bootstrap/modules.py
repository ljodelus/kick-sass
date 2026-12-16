# SPDX-License-Identifier: Apache-2.0
"""Registration of the modules: one line per module.

Adding a module means one line here, without changing the core.
"""

from kicksaas.kernel.types import IdGenerator
from kicksaas.modules.example.api import ExampleApi
from kicksaas.modules.example.infrastructure.config import register_example

__all__ = ["register_modules"]


def register_modules(ids: IdGenerator) -> ExampleApi:
    """Builds each module and returns the APIs the composition root keeps."""
    return register_example(ids)
