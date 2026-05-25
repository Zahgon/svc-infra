from __future__ import annotations

import sys
from pathlib import Path

import typer

from svc_infra.dx.changelog import Commit, generate_release_section
from svc_infra.dx.checks import (
    check_migrations_up_to_date,
    check_openapi_problem_schema,
)

app = typer.Typer(no_args_is_help=True, add_completion=False)






@app.command("changelog")
def cmd_changelog(
    version: str = typer.Argument(..., help="Version (e.g., 0.1.604)"),
    commits_file: str = typer.Option(None, help="Path to JSON lines of commits (sha,subject)"),
):
    """Generate a changelog section from commit messages.

    Expects Conventional Commits style for best grouping; falls back to Other.
    If commits_file is omitted, prints an example format.
    """
    pass


@app.command("ci")
def cmd_ci(
    run: bool = typer.Option(False, help="Execute the steps; default just prints a plan"),
    openapi: str | None = typer.Option(None, help="Path to OpenAPI JSON to lint"),
    project_root: str = typer.Option(".", help="Project root for migrations check"),
):
    """Print (or run) the CI steps locally to mirror the workflow."""
    pass


def main():  # pragma: no cover - CLI entrypoint
    app()


__all__ = ["main", "app"]
