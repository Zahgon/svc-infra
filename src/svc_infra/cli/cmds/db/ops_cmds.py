"""Database operations CLI commands.

Provides CLI commands for database administration:
- wait: Wait for database to be ready before proceeding
- kill-queries: Terminate queries blocking a specific table
"""

from __future__ import annotations

import asyncio
import os
import time

import typer


def cmd_wait(
    database_url: str | None = typer.Option(
        None,
        "--url",
        "-u",
        help="Database URL; overrides env SQL_URL.",
    ),
    timeout: int = typer.Option(
        60,
        "--timeout",
        "-t",
        help="Maximum time to wait in seconds.",
    ),
    interval: float = typer.Option(
        2.0,
        "--interval",
        "-i",
        help="Time between connection attempts in seconds.",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        "-q",
        help="Suppress progress messages.",
    ),
) -> None:
    """
    Wait for database to be ready.

    Attempts to connect to the database repeatedly until successful
    or timeout is reached. Useful in container startup scripts.

    Exit codes:
        0: Database is ready
        1: Timeout reached, database not ready
    """
    pass


def cmd_kill_queries(
    table: str = typer.Argument(
        ...,
        help="Table name to find blocking queries for.",
    ),
    database_url: str | None = typer.Option(
        None,
        "--url",
        "-u",
        help="Database URL; overrides env SQL_URL.",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        "-n",
        help="Show queries that would be killed without actually killing them.",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help="Terminate immediately (pg_terminate_backend) instead of cancel (pg_cancel_backend).",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        "-q",
        help="Suppress output except errors.",
    ),
) -> None:
    """
    Kill queries blocking operations on a table.

    Finds queries that hold locks on the specified table and attempts
    to cancel or terminate them. Useful when migrations are blocked.

    By default uses pg_cancel_backend (graceful). Use --force for
    pg_terminate_backend (immediate termination).

    Examples:
        svc-infra db kill-queries users
        svc-infra db kill-queries users --dry-run
        svc-infra db kill-queries users --force
    """
    pass


def register(app: typer.Typer) -> None:
    """Register database operations commands with the CLI app."""
    app.command("wait")(cmd_wait)
    app.command("kill-queries")(cmd_kill_queries)
