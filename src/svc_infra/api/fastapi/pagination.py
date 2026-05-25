from __future__ import annotations

import base64
import contextvars
import json
import logging
from collections.abc import Callable, Iterable, Sequence
from typing import (
    Any,
    Generic,
    TypeVar,
    cast,
)

from fastapi import Query, Request
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

T = TypeVar("T")


# ---------- Core query models ----------
class CursorParams(BaseModel):
    cursor: str | None = None
    limit: int = 50


class PageParams(BaseModel):
    page: int = 1
    page_size: int = 50


class FilterParams(BaseModel):
    q: str | None = None
    sort: str | None = None
    created_after: str | None = None
    created_before: str | None = None
    updated_after: str | None = None
    updated_before: str | None = None


# ---------- Envelope model ----------
class Paginated(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None = Field(None, description="Opaque cursor for next page")
    total: int | None = Field(None, description="Total items (optional)")


# ---------- Cursor helpers ----------
def _encode_cursor(payload: dict) -> str:
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_cursor(token: str | None) -> dict[Any, Any]:
    """Public: decode an incoming cursor token for debugging/ops."""
    if not token:
        return {}
    s = token + "=" * (-len(token) % 4)
    raw = base64.urlsafe_b64decode(s.encode("ascii")).decode("utf-8")
    return cast("dict[Any, Any]", json.loads(raw))


# ---------- Context ----------
class PaginationContext(Generic[T]):
    envelope: bool
    allow_cursor: bool
    allow_page: bool

    cursor_params: CursorParams | None
    page_params: PageParams | None
    filters: FilterParams | None
    limit_override: int | None

    def __init__(
        self,
        *,
        envelope: bool,
        allow_cursor: bool,
        allow_page: bool,
        cursor_params: CursorParams | None,
        page_params: PageParams | None,
        filters: FilterParams | None,
        limit_override: int | None = None,
    ):
        self.envelope = envelope
        self.allow_cursor = allow_cursor
        self.allow_page = allow_page
        self.cursor_params = cursor_params
        self.page_params = page_params
        self.filters = filters
        self.limit_override = limit_override

    @property
    def cursor(self) -> str | None:
        return (self.cursor_params or CursorParams()).cursor if self.allow_cursor else None

    @property
    def limit(self) -> int:
        # For cursor-based pagination, always honor the requested limit, even on the first page
        # (cursor may be None for the first page).
        if self.allow_cursor and self.cursor_params:
            return self.cursor_params.limit
        if self.allow_page and self.page_params:
            return self.limit_override or self.page_params.page_size
        return 50



    @property
    def offset(self) -> int:
        if self.cursor is None and self.allow_page and self.page and self.page_size:
            return (self.page - 1) * self.page_size
        return 0

    def wrap(
        self,
        items: list[T],
        *,
        next_cursor: str | None = None,
        total: int | None = None,
    ):
        if self.envelope:
            return Paginated[T](items=items, next_cursor=next_cursor, total=total)
        return items



_pagination_ctx: contextvars.ContextVar[PaginationContext | None] = contextvars.ContextVar(
    "pagination_ctx", default=None
)


def use_pagination() -> PaginationContext:
    ctx = _pagination_ctx.get()
    if ctx is None:
        # Safe defaults; if a route forgot to install the injector
        ctx = PaginationContext(
            envelope=False,
            allow_cursor=True,
            allow_page=False,
            cursor_params=CursorParams(),
            page_params=None,
            filters=None,
        )
    return ctx


# ---------- Utilities ----------
def text_filter(items: Iterable[T], q: str | None, *getters: Callable[[T], str]) -> list[T]:
    if not q:
        return list(items)
    ql = q.lower()
    out: list[T] = []
    for it in items:
        for g in getters:
            try:
                if ql in (g(it) or "").lower():
                    out.append(it)
                    break
            except Exception as e:
                logger.debug("text_filter getter failed for item: %s", e)
    return out


def sort_by(
    items: Iterable[T],
    *,
    key: Callable[[T], Any],
    desc: bool = False,
) -> list[T]:
    return sorted(items, key=key, reverse=desc)


def cursor_window(items, *, cursor, limit, key, descending: bool, offset: int = 0):
    # compute start_index
    if cursor:
        payload = decode_cursor(cursor)
        after = payload.get("after")
        ids = [key(x) for x in items]
        if descending:
            start_index = next((i for i, v in enumerate(ids) if v < after), len(items))
        else:
            start_index = next((i for i, v in enumerate(ids) if v > after), len(items))
    else:
        start_index = offset

    # take limit+1 to see if there’s another page
    slice_ = items[start_index : start_index + limit + 1]
    has_more = len(slice_) > limit
    window = slice_[:limit]

    next_cur = None
    if has_more and window:
        last_key = key(window[-1])
        next_cur = _encode_cursor({"after": last_key})

    return window, next_cur


# ---------- Dependency factories ----------
def make_pagination_injector(
    *,
    envelope: bool,
    allow_cursor: bool,
    allow_page: bool,
    default_limit: int = 50,
    max_limit: int = 200,
    include_filters: bool = False,
):
    """
    Returns a dependency with a signature that only includes the relevant query params.
    This keeps the generated OpenAPI in sync with actual behavior.
    """

    # Cursor-only (common case)
    if allow_cursor and not allow_page and not include_filters:


        return _inject_cursor

    # Cursor + filters
    if allow_cursor and not allow_page and include_filters:


        return _inject_cursor_with_filters

    # Page-only
    if not allow_cursor and allow_page:


        return _inject_page

    # Both cursor + page (rare; exposes all)

    return _inject_all


# ----- Convenience helpers for routers -----
def cursor_pager(
    default_limit: int = 50,
    max_limit: int = 200,
    *,
    envelope: bool = True,
    include_filters: bool = False,
):
    """
    The one-liner most routes should use.
    Produces OpenAPI with only: `cursor` and `limit` (plus filters if requested).
    """
    return make_pagination_injector(
        envelope=envelope,
        allow_cursor=True,
        allow_page=False,
        default_limit=default_limit,
        max_limit=max_limit,
        include_filters=include_filters,
    )
