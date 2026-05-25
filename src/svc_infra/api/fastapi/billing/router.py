from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.api.fastapi.middleware.idempotency import require_idempotency_key
from svc_infra.api.fastapi.tenancy.context import TenantId
from svc_infra.billing.async_service import AsyncBillingService
from svc_infra.billing.schemas import (
    UsageAckOut,
    UsageAggregateRow,
    UsageAggregatesOut,
    UsageIn,
)

router = APIRouter(prefix="/_billing", tags=["Billing"])


def get_service(tenant_id: TenantId, session: SqlSessionDep) -> AsyncBillingService:
    return AsyncBillingService(session=session, tenant_id=tenant_id)




