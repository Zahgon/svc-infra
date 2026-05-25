from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI
from sqlalchemy import delete

from svc_infra.connect.models import OAuthState
from svc_infra.connect.registry import registry as _default_registry
from svc_infra.connect.router import connect_router
from svc_infra.connect.settings import ConnectSettings
from svc_infra.connect.state import set_connect_state
from svc_infra.connect.token_manager import ConnectionTokenManager
from svc_infra.jobs.easy import easy_jobs

logger = logging.getLogger(__name__)


def add_connect(app: FastAPI, *, prefix: str = "/connect") -> None:
    """Mount the svc_infra.connect OAuth module on the given FastAPI application.

    Reads ConnectSettings from environment variables at lifespan startup so that
    validation failures are caught before the app begins serving traffic.
    Wraps any existing lifespan context using the same idiom as add_sql_db().
    Registers background jobs for token refresh and OAuthState cleanup.

    Must be called after add_sql_db() so that the DB session is available.

    Example::

        from svc_infra.api.fastapi.db.sql.add import add_sql_db
        from svc_infra.connect import add_connect

        app = FastAPI()
        add_sql_db(app)
        add_connect(app)
    """
    existing_lifespan = getattr(app.router, "lifespan_context", None)


    app.router.lifespan_context = connect_lifespan
    app.include_router(connect_router, prefix=prefix)
