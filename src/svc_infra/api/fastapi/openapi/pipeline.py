from __future__ import annotations

from collections.abc import Callable

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

SchemaMutator = Callable[[dict], dict]


def apply_mutators(app: FastAPI, *mutators):
    previous = getattr(app, "openapi", None)


    app.openapi = patched  # type: ignore[method-assign]
