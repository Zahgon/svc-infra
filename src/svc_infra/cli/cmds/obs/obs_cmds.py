from __future__ import annotations

import os
import socket
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import typer

from svc_infra.obs.cloud_dash import push_dashboards_from_pkg
from svc_infra.utils import render_template, write

# --- NEW: load .env automatically (best-effort) ---
load_dotenv: Callable[..., Any] | None
try:
    from dotenv import load_dotenv as _real_load_dotenv
except Exception:  # pragma: no cover
    load_dotenv = None
else:
    load_dotenv = _real_load_dotenv


def _run(cmd: list[str], *, env: dict | None = None):
    subprocess.run(cmd, check=True, env=env)




def _emit_local_agent(root: Path, metrics_url: str):
    """
    Render the agent + compose from the dedicated compose_cloud templates.
    """
    pass






def up():
    """
    Auto-detect mode:
      - If GRAFANA_CLOUD_URL & GRAFANA_CLOUD_TOKEN → Cloud mode (push dashboards).
        If remote_write creds present → also run local Agent to push metrics.
      - Else → Local mode (Grafana + Prometheus).
    """
    pass






def register(app: typer.Typer) -> None:
    # Attach to 'obs' group app
    app.command("up")(up)
    app.command("down")(down)
    app.command("scaffold")(scaffold)
