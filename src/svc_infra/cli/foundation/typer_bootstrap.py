from __future__ import annotations

from pathlib import Path

import typer

from svc_infra.app.env import find_env_file, load_env_if_present
from svc_infra.app.root import resolve_project_root


def pre_cli(app: typer.Typer) -> None:
