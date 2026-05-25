from collections.abc import Sequence
from typing import Annotated, Any, cast

from fastapi import APIRouter, Body, Depends, HTTPException

try:
    from motor.motor_asyncio import AsyncIOMotorDatabase

    HAS_MOTOR = True
except ImportError:  # pragma: no cover
    HAS_MOTOR = False
    AsyncIOMotorDatabase = Any  # type: ignore[assignment, misc]

from svc_infra.api.fastapi.db.http import (
    LimitOffsetParams,
    OrderParams,
    Page,
    SearchParams,
    dep_limit_offset,
    dep_order,
    dep_search,
)
from svc_infra.api.fastapi.dual.public import public_router
from svc_infra.db.nosql.mongo.client import acquire_db
from svc_infra.db.nosql.service import NoSqlService

DBDep = Annotated[AsyncIOMotorDatabase, Depends(acquire_db)]


def _parse_sort(
    order_spec: str | None, allowed_order_fields: list[str] | None
) -> list[tuple[str, int]]:
    if not order_spec:
        return []
    out: list[tuple[str, int]] = []
    for raw in [p.strip() for p in order_spec.split(",") if p.strip()]:
        field = raw[1:] if raw.startswith("-") else raw
        if allowed_order_fields and field not in allowed_order_fields:
            continue
        out.append((field, -1 if raw.startswith("-") else 1))
    return out


def make_crud_router_plus_mongo(
    *,
    service: NoSqlService,
    read_schema: type[Any],
    create_schema: type[Any],
    update_schema: type[Any],
    prefix: str,
    tags: list[str] | None = None,
    search_fields: Sequence[str] | None = None,
    default_ordering: str | None = None,
    allowed_order_fields: list[str] | None = None,
    mount_under_db_prefix: bool = True,
) -> APIRouter:
    read_model = cast("Any", read_schema)
    page_model = cast("Any", Page[read_schema])  # type: ignore[valid-type]

    router_prefix = ("/_mongo" + prefix) if mount_under_db_prefix else prefix
    router = public_router(
        prefix=router_prefix,
        tags=tags or [prefix.strip("/")],
        redirect_slashes=False,
    )

    # LIST

    # GET by id

    # CREATE

    # UPDATE

    # DELETE

    return router
