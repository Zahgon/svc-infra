from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.api.fastapi.tenancy.context import TenantId

from .models import PlanEntitlement, Subscription, UsageAggregate


async def _current_subscription(session: AsyncSession, tenant_id: str) -> Subscription | None:
    now = datetime.now(tz=UTC)
    row = (
        (
            await session.execute(
                select(Subscription)
                .where(Subscription.tenant_id == tenant_id)
                .order_by(Subscription.effective_at.desc())
            )
        )
        .scalars()
        .first()
    )
    if row is None:
        return None
    # basic check: if ended_at is set and in the past, treat as inactive
    if row.ended_at is not None and row.ended_at <= now:
        return None
    return row


def require_quota(metric: str, *, window: str = "day", soft: bool = True):

    return _dep


QuotaDep = Annotated[None, Depends(require_quota)]

__all__ = ["require_quota"]
