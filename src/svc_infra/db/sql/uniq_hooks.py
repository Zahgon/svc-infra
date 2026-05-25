from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import Any

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from svc_infra.db.sql.repository import SqlRepository
from svc_infra.db.sql.service_with_hooks import SqlServiceWithHooks

from .uniq import _as_tuple

ColumnSpec = str | Sequence[str]


def _all_present(data: dict[str, Any], fields: Sequence[str]) -> bool:
    return all(f in data for f in fields)


def _nice_label(fields: Sequence[str], data: dict[str, Any]) -> str:
    if len(fields) == 1:
        f = fields[0]
        return f"{f}={data.get(f)!r}"
    return "(" + ", ".join(f"{f}={data.get(f)!r}" for f in fields) + ")"


def dedupe_sql_service(
    repo: SqlRepository,
    *,
    unique_cs: Iterable[ColumnSpec] = (),
    unique_ci: Iterable[ColumnSpec] = (),
    tenant_field: str | None = None,
    messages: dict[tuple[str, ...], str] | None = None,
    pre_create: Callable[[dict], dict] | None = None,
    pre_update: Callable[[dict], dict] | None = None,
):
    """
    Build a Service subclass with uniqueness pre-checks:
      • Pre-create/update checks against given specs.
      • Default 409 messages like "Record with email='x' already exists."
      • Developer can override per-spec messages with `messages`.
    """
    pass
