from __future__ import annotations

import copy
from collections.abc import Iterable

from fastapi import FastAPI
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import HTMLResponse

from svc_infra.app.env import CURRENT_ENVIRONMENT, DEV_ENV, LOCAL_ENV, Environment

# (prefix, swagger_path, redoc_path, openapi_path, title)
DOC_SCOPES: list[tuple[str, str, str, str, str]] = []

_HTTP_METHODS = {"get", "put", "post", "delete", "patch", "options", "head", "trace"}


























