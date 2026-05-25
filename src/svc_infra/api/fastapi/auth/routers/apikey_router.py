from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, cast
from uuid import UUID

from fastapi import HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select

from svc_infra.api.fastapi.auth.security import Identity
from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.api.fastapi.dual.protected import user_router
from svc_infra.api.fastapi.openapi.responses import CONFLICT, NOT_FOUND
from svc_infra.api.fastapi.paths.auth import (
    CREATE_KEY_PATH,
    DELETE_KEY_PATH,
    LIST_KEYS_PATH,
    REVOKE_KEY_PATH,
)
from svc_infra.db.sql.apikey import get_apikey_model


class ApiKeyCreateIn(BaseModel):
    name: str
    user_id: str | None = None
    scopes: list[str] = Field(default_factory=list)
    ttl_hours: int | None = 24 * 365  # default 1y


class ApiKeyOut(BaseModel):
    id: str
    name: str
    user_id: str | None
    key: str | None = None
    key_prefix: str
    scopes: list[str]
    active: bool
    expires_at: datetime | None
    last_used_at: datetime | None


def _to_uuid(val):
    return val if isinstance(val, UUID) else UUID(str(val))


def apikey_router():
    r = user_router()
    ApiKey = get_apikey_model()


    @r.get(
        LIST_KEYS_PATH,
        response_model=list[ApiKeyOut],
        description="List API keys. Non-superusers see only their own keys.",
    )
    async def list_keys(sess: SqlSessionDep, p: Identity):
        q: Any = select(ApiKey)
        if not getattr(p.user, "is_superuser", False):
            q = q.where(ApiKey.user_id == p.user.id)  # type: ignore[attr-defined]
        rows = (await sess.execute(q)).scalars().all()
        return [
            ApiKeyOut(
                id=str(x.id),
                name=x.name,
                user_id=str(x.user_id) if x.user_id else None,
                key=None,
                key_prefix=x.key_prefix,
                scopes=x.scopes,
                active=x.active,
                expires_at=x.expires_at,
                last_used_at=x.last_used_at,
            )
            for x in rows
        ]



    return r
