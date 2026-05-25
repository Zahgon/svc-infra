from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, cast

import typer
from sqlalchemy import text
from sqlalchemy.engine import Engine

from svc_infra.db.sql.utils import build_engine

try:  # SQLAlchemy async extras are optional
    import sqlalchemy.ext.asyncio as sa_async
except Exception:  # pragma: no cover - fallback when async extras unavailable
    sa_async = None  # type: ignore[assignment]


def export_tenant(
    table: str = typer.Argument(..., help="Qualified table name to export (e.g., public.items)"),
    tenant_id: str = typer.Option(..., "--tenant-id", help="Tenant id value to filter by."),
    tenant_field: str = typer.Option("tenant_id", help="Column name for tenant id filter."),
    output: Path | None = typer.Option(None, "--output", help="Output file; defaults to stdout."),
    limit: int | None = typer.Option(None, help="Max rows to export."),
    database_url: str | None = typer.Option(
        None, "--database-url", help="Overrides env SQL_URL for this command."
    ),
):
    """Export rows for a tenant from a given SQL table as JSON array."""
    pass


def register(app_root: typer.Typer) -> None:
    # Attach directly to the provided 'sql' group app
    app_root.command("export-tenant")(export_tenant)
