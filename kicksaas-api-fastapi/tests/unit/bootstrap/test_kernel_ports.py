# SPDX-License-Identifier: Apache-2.0
from collections.abc import Callable
from uuid import uuid4

import pytest

from kicksaas.bootstrap.kernel_ports import (
    NotWiredAccessDecision,
    NotWiredActorContext,
    NotWiredMaintenance,
    NotWiredModuleActivation,
    NotWiredQuotaPolicy,
    PortNotWiredError,
)
from kicksaas.kernel.types import ModuleName, OrganizationId, UserAccountId

ACCOUNT = UserAccountId(uuid4())
ORGANIZATION = OrganizationId(uuid4())
CRM = ModuleName("crm")


@pytest.mark.parametrize(
    ("call", "port"),
    [
        (lambda: NotWiredActorContext().describe(ACCOUNT, ORGANIZATION), "ActorContextPort"),
        (
            lambda: NotWiredAccessDecision().may_do(ACCOUNT, ORGANIZATION, CRM, "read"),
            "AccessDecisionPort",
        ),
        (lambda: NotWiredModuleActivation().is_active(ORGANIZATION, CRM), "ModuleActivationPort"),
        (lambda: NotWiredQuotaPolicy().limit_of(ORGANIZATION, "seats"), "QuotaPolicyPort"),
        (lambda: NotWiredMaintenance().current(), "MaintenancePort"),
    ],
)
def test_provisional_ports_refuse_every_call(call: Callable[[], object], port: str) -> None:
    with pytest.raises(PortNotWiredError, match=port):
        call()
