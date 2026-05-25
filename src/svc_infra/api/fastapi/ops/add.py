from __future__ import annotations

import os
from collections.abc import Callable

from fastapi import FastAPI, HTTPException, Request
from starlette.responses import JSONResponse


def add_probes(
    app: FastAPI,
    *,
    prefix: str = "/_ops",
    include_in_schema: bool = False,
) -> None:
    """Mount basic liveness/readiness/startup probes under prefix."""
    from svc_infra.api.fastapi.dual.public import public_router

    router = public_router(prefix=prefix, tags=["ops"], include_in_schema=include_in_schema)




    app.include_router(router)


def add_maintenance_mode(
    app: FastAPI,
    *,
    env_var: str = "MAINTENANCE_MODE",
    exempt_prefixes: tuple[str, ...] | None = None,
) -> None:
    """Enable a simple maintenance gate controlled by an env var.

    When MAINTENANCE_MODE is truthy, all non-GET requests return 503.
    """



def circuit_breaker_dependency(limit: int = 100, window_seconds: int = 60) -> Callable:
    """Return a dependency that can trip rejective errors based on external metrics.

    This is a placeholder; callers can swap with a provider that tracks failures and opens the
    breaker. Here, we read an env var to simulate an open breaker.
    """


    return _dep


__all__ = ["add_probes", "add_maintenance_mode", "circuit_breaker_dependency"]
