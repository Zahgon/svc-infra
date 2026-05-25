from collections.abc import Callable, Sequence
from typing import Annotated, Any, TypeVar, cast

from fastapi import APIRouter, Body, Depends, HTTPException
from pydantic import BaseModel

from svc_infra.api.fastapi.db.http import (
    LimitOffsetParams,
    OrderParams,
    Page,
    SearchParams,
    build_order_by,
    dep_limit_offset,
    dep_order,
    dep_search,
)
from svc_infra.api.fastapi.dual.public import public_router
from svc_infra.db.sql.service import SqlService
from svc_infra.db.sql.tenant import TenantSqlService

from ...tenancy.context import TenantId
from .session import SqlSessionDep

CreateModel = TypeVar("CreateModel", bound=BaseModel)
ReadModel = TypeVar("ReadModel", bound=BaseModel)
UpdateModel = TypeVar("UpdateModel", bound=BaseModel)


def make_crud_router_plus_sql(
    *,
    model: type[Any],
    service: SqlService,
    read_schema: type[ReadModel],
    create_schema: type[CreateModel],
    update_schema: type[UpdateModel],
    prefix: str,
    tags: list[str] | None = None,
    search_fields: Sequence[str] | None = None,
    default_ordering: str | None = None,
    allowed_order_fields: list[str] | None = None,
    mount_under_db_prefix: bool = True,
) -> APIRouter:
    router_prefix = ("/_sql" + prefix) if mount_under_db_prefix else prefix
    router = public_router(
        prefix=router_prefix,
        tags=tags or [prefix.strip("/")],
        redirect_slashes=False,
    )

    def _coerce_id(v: Any) -> Any:
        """Best-effort coercion of path ids: cast digit-only strings to int.

        Keeps original type otherwise to avoid breaking non-integer IDs.
        """
        if isinstance(v, str) and v.isdigit():
            try:
                return int(v)
            except Exception:
                return v
        return v

    def _parse_ordering_to_fields(order_spec: str | None) -> list[str]:
        if not order_spec:
            return []
        pieces = [p.strip() for p in order_spec.split(",") if p.strip()]
        fields: list[str] = []
        for p in pieces:
            name = p[1:] if p.startswith("-") else p
            if allowed_order_fields and name not in (allowed_order_fields or []):
                continue
            fields.append(p)
        return fields

    # -------- LIST --------

    # -------- GET by id --------

    # -------- CREATE --------

    # -------- UPDATE --------

    # -------- DELETE --------

    return router


def make_tenant_crud_router_plus_sql(
    *,
    model: type[Any],
    service_factory: Callable[[], Any],  # factory that returns a SqlService (will be wrapped)
    read_schema: type[ReadModel],
    create_schema: type[CreateModel],
    update_schema: type[UpdateModel],
    prefix: str,
    tenant_field: str = "tenant_id",
    tags: list[str] | None = None,
    search_fields: Sequence[str] | None = None,
    default_ordering: str | None = None,
    allowed_order_fields: list[str] | None = None,
    mount_under_db_prefix: bool = True,
) -> APIRouter:
    """Like make_crud_router_plus_sql, but requires TenantId and scopes all operations."""
    router_prefix = ("/_sql" + prefix) if mount_under_db_prefix else prefix
    router = public_router(
        prefix=router_prefix,
        tags=tags or [prefix.strip("/")],
        redirect_slashes=False,
    )

    # Evaluate the base service once to preserve in-memory state across requests in tests/local.
    # Consumers may pass either an instance or a zero-arg factory function.
    try:
        _base_instance = service_factory() if callable(service_factory) else service_factory
    except TypeError:
        # If the callable requires args, assume it's already an instance
        _base_instance = service_factory

    def _coerce_id(v: Any) -> Any:
        """Best-effort coercion of path ids: cast digit-only strings to int.
        Keeps original type otherwise.
        """
        if isinstance(v, str) and v.isdigit():
            try:
                return int(v)
            except Exception:
                return v
        return v

    def _parse_ordering_to_fields(order_spec: str | None) -> list[str]:
        if not order_spec:
            return []
        pieces = [p.strip() for p in order_spec.split(",") if p.strip()]
        fields: list[str] = []
        for p in pieces:
            name = p[1:] if p.startswith("-") else p
            if allowed_order_fields and name not in (allowed_order_fields or []):
                continue
            fields.append(p)
        return fields

    # create per-request service with tenant scoping
    async def _svc(session: SqlSessionDep, tenant_id: TenantId):
        repo_or_service = getattr(_base_instance, "repo", _base_instance)
        svc: Any = TenantSqlService(repo_or_service, tenant_id=tenant_id, tenant_field=tenant_field)
        return svc






    return router


__all__ = ["make_crud_router_plus_sql", "make_tenant_crud_router_plus_sql"]
