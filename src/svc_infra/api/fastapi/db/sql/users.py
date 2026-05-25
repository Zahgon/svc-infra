from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any
from uuid import UUID

from fastapi import Depends
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users.manager import BaseUserManager, UUIDIDMixin

from svc_infra.api.fastapi.auth.email import AuthEmailConfig, _send_auth_email
from svc_infra.api.fastapi.auth.settings import get_auth_settings, resolve_jwt_secret
from svc_infra.api.fastapi.dual.dualize import dualize_public, dualize_user
from svc_infra.api.fastapi.dual.router import DualAPIRouter
from svc_infra.app.env import CURRENT_ENVIRONMENT, DEV_ENV, LOCAL_ENV
from svc_infra.security.jwt_rotation import RotatingJWTStrategy

from ...auth.security import auth_login_path
from .session import SqlSessionDep


def get_fastapi_users(
    user_model: Any,
    user_schema_read: Any,
    user_schema_create: Any,
    user_schema_update: Any,
    *,
    public_auth_prefix: str = "/auth",
    auth_email_config: AuthEmailConfig | None = None,
) -> tuple[
    FastAPIUsers,
    AuthenticationBackend,
    DualAPIRouter,
    DualAPIRouter,
    Callable,
    DualAPIRouter,
    DualAPIRouter,
    DualAPIRouter,
]:
    from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase


    class UserManager(UUIDIDMixin, BaseUserManager[Any, UUID]):
        reset_password_token_secret = "unused"
        verification_token_secret = "unused"




        async def on_after_reset_password(self, user: Any, request=None):
            # Optional: audit/log, notify, etc. Keep it no-op by default.
            pass



    bearer_transport = BearerTransport(tokenUrl=auth_login_path)
    auth_backend = AuthenticationBackend(
        name="jwt", transport=bearer_transport, get_strategy=get_jwt_strategy
    )
    fastapi_users = FastAPIUsers(get_user_manager, [auth_backend])

    # IMPORTANT: requires_verification=True forces unverified users to be rejected on login.
    auth_router = dualize_public(
        fastapi_users.get_auth_router(auth_backend, requires_verification=True)
    )
    users_router = dualize_user(
        fastapi_users.get_users_router(user_schema_read, user_schema_update)
    )
    register_router = dualize_public(
        fastapi_users.get_register_router(user_schema_read, user_schema_create)
    )
    verify_router = dualize_public(fastapi_users.get_verify_router(user_schema_read))
    reset_router = dualize_public(fastapi_users.get_reset_password_router())

    return (
        fastapi_users,
        auth_backend,
        auth_router,
        users_router,
        get_jwt_strategy,
        register_router,
        verify_router,
        reset_router,
    )
