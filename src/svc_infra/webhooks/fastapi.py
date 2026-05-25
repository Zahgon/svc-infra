from __future__ import annotations

from collections.abc import Callable, Sequence

from fastapi import HTTPException, Request, status

from .signing import verify, verify_any


def require_signature(
    secrets_provider: Callable[[], str | Sequence[str]],
    *,
    header_name: str = "X-Signature",
):

    return _dep
