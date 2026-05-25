from __future__ import annotations

from collections.abc import Iterable

from svc_infra.db.outbox import OutboxStore
from svc_infra.jobs.queue import JobQueue


def make_outbox_tick(
    outbox: OutboxStore,
    queue: JobQueue,
    *,
    topics: Iterable[str] | None = None,
    job_name_prefix: str = "outbox",
):
    """Return an async task function to move one outbox message into the job queue.

    - It fetches at most one unprocessed message per tick to avoid starving others.
    - The enqueued job name is f"{job_name_prefix}.{topic}" to allow routing.
    - The job payload contains `outbox_id`, `topic`, and original `payload`.
    """

    dispatched: set[int] = set()


    return _tick
