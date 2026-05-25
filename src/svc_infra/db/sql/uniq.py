from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from sqlalchemy import Index, func

from svc_infra.db.utils import KeySpec
from svc_infra.db.utils import as_tuple as _as_tuple


def make_unique_sql_indexes(
    model: type[Any],
    *,
    unique_cs: Iterable[KeySpec] = (),
    unique_ci: Iterable[KeySpec] = (),
    tenant_field: str | None = None,
    name_prefix: str = "uq",
) -> list[Index]:
    """Return SQLAlchemy Index objects that enforce uniqueness.

    - unique_cs: case-sensitive unique specs
    - unique_ci: case-insensitive unique specs (lower(column))
    - tenant_field: if provided, create two partial unique indexes:
        * tenant IS NULL (global bucket)
        * tenant IS NOT NULL (scoped per-tenant)

    Declare right after your model class; Alembic or metadata.create_all will pick them up.
    """
    pass
