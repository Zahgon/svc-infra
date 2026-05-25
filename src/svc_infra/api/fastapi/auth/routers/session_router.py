from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from svc_infra.api.fastapi.auth.security import Identity
from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.security.models import AuthSession
from svc_infra.security.permissions import RequirePermission


def build_session_router() -> APIRouter:
    router = APIRouter(prefix="/sessions", tags=["sessions"])


    # NOTE: /me/all must be defined BEFORE /{session_id} routes to avoid "me" being matched as session_id
    @router.delete(
        "/me/all",
        status_code=204,
        dependencies=[RequirePermission("security.session.revoke")],
    )
    async def delete_all_sessions(identity: Identity, db: SqlSessionDep):
        """Revoke and delete all sessions for the current user (clears history)."""
        pass


    @router.delete(
        "/{session_id}",
        status_code=204,
        dependencies=[RequirePermission("security.session.revoke")],
    )
    async def delete_session(session_id: str, identity: Identity, db: SqlSessionDep):
        """Revoke and permanently delete a session from history."""
        pass

    return router


__all__ = ["build_session_router"]
