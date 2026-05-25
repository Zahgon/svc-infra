"""Health check CLI commands.

Provides CLI commands for health checking:
- check: Check health of a URL endpoint
"""

from __future__ import annotations

import asyncio
import json

import typer


def cmd_check(
    url: str = typer.Argument(
        ...,
        help="URL of the health endpoint to check.",
    ),
    timeout: float = typer.Option(
        10.0,
        "--timeout",
        "-t",
        help="Request timeout in seconds.",
    ),
    json_output: bool = typer.Option(
        False,
        "--json",
        "-j",
        help="Output as JSON.",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Show detailed response.",
    ),
) -> None:
    """
    Check health of a URL endpoint.

    Fetches the URL and reports the health status based on HTTP response.
    Expects the endpoint to return 200 for healthy status.

    Examples:
        svc-infra health check http://localhost:8000/health
        svc-infra health check http://api:8080/ready --timeout 5
        svc-infra health check http://localhost:8000/health --json

    Exit codes:
        0: Healthy (HTTP 2xx)
        1: Unhealthy or unreachable
    """
    pass


def cmd_wait(
    url: str = typer.Argument(
        ...,
        help="URL of the health endpoint to wait for.",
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
        help="Time between checks in seconds.",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        "-q",
        help="Suppress progress messages.",
    ),
) -> None:
    """
    Wait for a health endpoint to become healthy.

    Repeatedly checks the URL until it returns a healthy response
    or timeout is reached.

    Examples:
        svc-infra health wait http://localhost:8000/health
        svc-infra health wait http://api:8080/ready --timeout 120

    Exit codes:
        0: Endpoint became healthy
        1: Timeout reached, endpoint not healthy
    """
    pass


def register(app: typer.Typer) -> None:
    """Register health check commands with the CLI app."""
    app.command("check")(cmd_check)
    app.command("wait")(cmd_wait)
