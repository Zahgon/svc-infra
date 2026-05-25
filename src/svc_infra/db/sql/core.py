from __future__ import annotations

import contextlib
import io
import os
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url

from svc_infra.app.env import prepare_env
from svc_infra.db.sql.constants import ALEMBIC_INI_TEMPLATE, ALEMBIC_SCRIPT_TEMPLATE
from svc_infra.db.sql.utils import (
    build_alembic_config,
    build_engine,
    ensure_database_exists,
    ensure_db_at_head,
    get_database_url_from_env,
    is_async_url,
    render_env_py,
    repair_alembic_state_if_needed,
)

# ---------- Alembic init ----------


def init_alembic(
    *,
    script_location: str = "migrations",
    discover_packages: Sequence[str] | None = None,
    overwrite: bool = False,
) -> Path:
    """
    Initialize alembic.ini + migrations/ scaffold.

    Auto-detects async vs. sync from SQL_URL; defaults to sync if the URL
    can't be resolved at init time.

    Returns:
        Path to the created migrations directory.
    """
    pass




def revision(
    message: str,
    *,
    autogenerate: bool = False,
    head: str | None = "head",
    branch_label: str | None = None,
    version_path: str | None = None,
    sql: bool = False,
    ensure_head_before_autogenerate: bool = True,
) -> dict:
    """
    Create a new Alembic revision.

    Example (autogenerate):
        >>> revision("..", "add orders", autogenerate=True)

    Requirements:
        - SQL_URL must be set in the environment.
        - Model discovery is automatic (prefers ModelBase.metadata).
    """
    pass


def upgrade(
    revision_target: str = "head",
    *,
    database_url: str | None = None,
) -> dict:
    """
    Apply migrations forward.

    Example:
        >>> upgrade("..")          # to head
        >>> upgrade("..", "base")  # or to a specific rev
    """
    root = prepare_env()
    cfg = build_alembic_config(root)
    repair_alembic_state_if_needed(cfg)
    command.upgrade(cfg, revision_target)
    return {
        "ok": True,
        "action": "upgrade",
        "project_root": str(root),
        "target": revision_target,
    }


def downgrade(
    *,
    revision_target: str = "-1",
    database_url: str | None = None,
) -> dict:
    """Revert migrations down to the specified revision or relative step.

    Args:
        revision_target: Target revision identifier or relative step (e.g. "-1").
    """
    pass


def current(
    verbose: bool = False,
    *,
    database_url: str | None = None,
) -> dict:
    """Print the current database revision(s)."""
    pass


def history(
    *,
    verbose: bool = False,
    database_url: str | None = None,
) -> dict:
    """Show the migration history for this project."""
    pass


def stamp(
    *,
    revision_target: str = "head",
    database_url: str | None = None,
) -> dict:
    """Set the current database revision without running migrations. Useful for marking an existing database as up-to-date."""
    pass


def merge_heads(
    *,
    message: str | None = None,
    database_url: str | None = None,
) -> dict:
    """Create a merge revision that joins multiple migration heads."""
    pass


# ---------- High-level convenience API ----------


@dataclass(frozen=True)
class SetupAndMigrateResult:
    """Structured outcome of setup_and_migrate."""

    project_root: Path
    migrations_dir: Path
    alembic_ini: Path
    created_initial_revision: bool
    created_followup_revision: bool
    upgraded: bool

    def to_dict(self) -> dict:
        return {
            "project_root": str(self.project_root),
            "migrations_dir": str(self.migrations_dir),
            "alembic_ini": str(self.alembic_ini),
            "created_initial_revision": self.created_initial_revision,
            "created_followup_revision": self.created_followup_revision,
            "upgraded": self.upgraded,
        }


def setup_and_migrate(
    *,
    overwrite_scaffold: bool = False,
    create_db_if_missing: bool = True,
    create_followup_revision: bool = True,
    initial_message: str = "initial schema",
    followup_message: str = "autogen",
    database_url: str | None = None,
    discover_packages: Sequence[str] | None = None,
) -> dict:
    """
    Ensure DB + Alembic are ready and up-to-date.

    Auto-detects async vs. sync from SQL_URL.
    """
    pass


__all__ = [
    # env helpers
    "get_database_url_from_env",
    "is_async_url",
    # engines and db bootstrap
    "build_engine",
    "ensure_database_exists",
    # alembic init and commands
    "init_alembic",
    "revision",
    "upgrade",
    "downgrade",
    "current",
    "history",
    "stamp",
    "merge_heads",
    # high-level
    "setup_and_migrate",
    "SetupAndMigrateResult",
]
