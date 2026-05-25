from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from svc_infra.jobs.queue import Job, JobQueue
from svc_infra.jobs.scheduler import InMemoryScheduler
from svc_infra.webhooks.service import WebhookService

from .async_service import AsyncBillingService


async def job_aggregate_daily(
    session: AsyncSession, *, tenant_id: str, metric: str, day_start: datetime
) -> None:
    """
    Aggregate usage for a tenant/metric for the given day_start (UTC).

    Intended to be called from a scheduler/worker with an AsyncSession created by the host app.
    """
    pass


async def job_generate_monthly_invoice(
    session: AsyncSession,
    *,
    tenant_id: str,
    period_start: datetime,
    period_end: datetime,
    currency: str,
) -> str:
    """
    Generate a monthly invoice for a tenant between [period_start, period_end).
    Returns the internal invoice id.
    """
    pass


# -------- Job helpers and handlers (scheduler/worker wiring) ---------

BILLING_AGGREGATE_JOB = "billing.aggregate_daily"
BILLING_INVOICE_JOB = "billing.generate_monthly_invoice"






def make_daily_aggregate_tick(
    queue: JobQueue,
    *,
    tenant_id: str,
    metric: str,
    when: datetime | None = None,
):
    """Return an async function that enqueues a daily aggregate job.

    This is a simple helper for local/dev schedulers; it schedules an aggregate
    for the UTC day of ``when`` (or now). Call repeatedly via a scheduler.
    """
    pass


def make_billing_job_handler(
    *,
    session_factory: async_sessionmaker[AsyncSession],
    webhooks: WebhookService,
) -> Callable[[Job], Awaitable[None]]:
    """Create a worker handler that processes billing jobs and emits webhooks.

    Supported jobs and their expected payloads:
    - billing.aggregate_daily {tenant_id, metric, day_start: ISO8601}
      → emits topic 'billing.usage_aggregated'
    - billing.generate_monthly_invoice {tenant_id, period_start: ISO8601, period_end: ISO8601, currency}
      → emits topic 'billing.invoice.created'
    """

    async def _maybe_commit(session: Any) -> None:
        """Commit if the session exposes a commit method (await if coroutine).

        This makes the handler resilient in tests/dev where a dummy session is used.
        """
        commit = getattr(session, "commit", None)
        if callable(commit):
            result = commit()
            if inspect.isawaitable(result):
                await result

    async def _handler(job: Job) -> None:
        name = job.name
        data: dict[str, Any] = job.payload or {}
        if name == BILLING_AGGREGATE_JOB:
            tenant_id = str(data.get("tenant_id"))
            metric = str(data.get("metric"))
            day_raw = data.get("day_start")
            if not tenant_id or not metric or not day_raw:
                return
            day_start = datetime.fromisoformat(str(day_raw))
            async with session_factory() as session:
                svc = AsyncBillingService(session=session, tenant_id=tenant_id)
                total = await svc.aggregate_daily(metric=metric, day_start=day_start)
                await _maybe_commit(session)
            webhooks.publish(
                "billing.usage_aggregated",
                {
                    "tenant_id": tenant_id,
                    "metric": metric,
                    "day_start": day_start.astimezone(UTC).isoformat(),
                    "total": int(total),
                },
            )
            return
        if name == BILLING_INVOICE_JOB:
            tenant_id = str(data.get("tenant_id"))
            period_start_raw = data.get("period_start")
            period_end_raw = data.get("period_end")
            currency = str(data.get("currency"))
            if not tenant_id or not period_start_raw or not period_end_raw or not currency:
                return
            period_start = datetime.fromisoformat(str(period_start_raw))
            period_end = datetime.fromisoformat(str(period_end_raw))
            async with session_factory() as session:
                svc = AsyncBillingService(session=session, tenant_id=tenant_id)
                invoice_id = await svc.generate_monthly_invoice(
                    period_start=period_start, period_end=period_end, currency=currency
                )
                await _maybe_commit(session)
            webhooks.publish(
                "billing.invoice.created",
                {
                    "tenant_id": tenant_id,
                    "invoice_id": invoice_id,
                    "period_start": period_start.astimezone(UTC).isoformat(),
                    "period_end": period_end.astimezone(UTC).isoformat(),
                    "currency": currency,
                },
            )
            return
        # Ignore unrelated jobs

    return _handler


def add_billing_jobs(
    *,
    scheduler: InMemoryScheduler,
    queue: JobQueue,
    jobs: list[dict],
) -> None:
    """Register simple interval-based billing job enqueuers.

    jobs: list of dicts with shape {"name": "aggregate", "tenant_id": ..., "metric": ..., "interval_seconds": 86400}
          or {"name": "invoice", "tenant_id": ..., "period_start": ISO, "period_end": ISO, "currency": ..., "interval_seconds": 2592000}
    """
    pass
