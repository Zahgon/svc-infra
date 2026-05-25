from __future__ import annotations

import logging
import os
from collections.abc import Sequence
from enum import StrEnum
from typing import cast

from pydantic import BaseModel

from svc_infra.app.env import IS_PROD, Environment


# --- Log Format and Level Options ---
class LogFormatOptions(StrEnum):
    PLAIN = "plain"
    JSON = "json"


class LogLevelOptions(StrEnum):
    CRITICAL = "CRITICAL"
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"
    DEBUG = "DEBUG"
    NOTSET = "NOTSET"


# --- Pydantic Logging Config Model ---
class LoggingConfig(BaseModel):
    level: LogLevelOptions | None = None
    fmt: LogFormatOptions | None = None


# --- JSON Formatter for Structured Logs ---
class JsonFormatter(logging.Formatter):
    """Structured JSON formatter for prod and CI logs."""



# --- Helpers to Read Level/Format ---
def _read_level() -> str:
    explicit = os.getenv("LOG_LEVEL")
    if explicit:
        return explicit.upper()
    from svc_infra.app.env import pick

    return cast(
        "str",
        pick(prod="INFO", nonprod="DEBUG", dev="DEBUG", test="DEBUG", local="DEBUG"),
    ).upper()


def _read_format() -> str:
    fmt = os.getenv("LOG_FORMAT")
    if fmt:
        return fmt.lower()
    return "json" if IS_PROD else "plain"


def _parse_paths_csv(val: str | None) -> list[str]:
    if not val:
        return []
    parts: list[str] = []
    for part in val.replace(",", " ").split():
        p = part.strip()
        if p:
            parts.append(p if p.startswith("/") else f"/{p}")
    return parts


def _env_name_list_to_enum_values(env_names: Sequence[str] | None) -> set[str]:
    """
    Normalize a list like ["prod","test"] into the canonical Environment.value strings.
    Accepts any case and synonyms handled upstream by Environment.
    """
    if not env_names:
        return set()
    normed: set[str] = set()
    # Build a small lookup map {alias -> canonical value}
    alias_map = {
        "local": Environment.LOCAL.value,
        "dev": Environment.DEV.value,
        "development": Environment.DEV.value,
        "test": Environment.TEST.value,
        "preview": Environment.TEST.value,
        "staging": Environment.TEST.value,
        "prod": Environment.PROD.value,
        "production": Environment.PROD.value,
    }
    for name in env_names:
        key = (name or "").strip().lower()
        if not key:
            continue
        if key in (e.value for e in Environment):
            normed.add(key)
        elif key in alias_map:
            normed.add(alias_map[key])
    return normed
