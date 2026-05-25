"""
Cache decorators and utilities for read/write operations.

This module provides high-level decorators for caching read operations,
invalidating cache on write operations, and managing cache recaching strategies.
"""

from __future__ import annotations

import inspect
import logging
from collections.abc import Awaitable, Callable, Iterable
from typing import Any

from cashews import cache as _cache

from svc_infra.cache.backend import alias as _alias
from svc_infra.cache.backend import setup_cache as _setup_cache
from svc_infra.cache.backend import wait_ready as _wait_ready

from .keys import build_key_template, build_key_variants_renderer, resolve_tags
from .recache import RecachePlan, RecacheSpec, execute_recache, recache
from .resources import Resource, entity, resource
from .tags import invalidate_tags
from .ttl import validate_ttl
from .utils import validate_cache_key

logger = logging.getLogger(__name__)


# ---------- Cache Initialization ----------


def init_cache(
    *, url: str | None = None, prefix: str | None = None, version: str | None = None
) -> None:
    """
    Initialize cache synchronously.

    Args:
        url: Cache backend URL
        prefix: Cache key prefix
        version: Cache version
    """
    _setup_cache(url=url, prefix=prefix, version=version)


async def init_cache_async(
    *, url: str | None = None, prefix: str | None = None, version: str | None = None
) -> None:
    """
    Initialize cache asynchronously and wait for readiness.

    Args:
        url: Cache backend URL
        prefix: Cache key prefix
        version: Cache version
    """
    _setup_cache(url=url, prefix=prefix, version=version)
    await _wait_ready()


# ---------- Cache Read Operations ----------


def cache_read(
    *,
    key: str | tuple[str, ...],
    ttl: int | None = None,
    tags: Iterable[str] | Callable[..., Iterable[str]] | None = None,
    early_ttl: int | None = None,
    refresh: bool | None = None,
):
    """
    Cache decorator for read operations with version-resilient key handling.

    This decorator wraps functions to cache their results using the cashews library.
    It handles tuple keys by converting them to template strings and applies
    namespace prefixes automatically.

    Args:
        key: Cache key template (string or tuple of strings)
        ttl: Time to live in seconds (defaults to TTL_DEFAULT)
        tags: Cache tags for invalidation (static list or callable)
        early_ttl: Early expiration time for cache warming
        refresh: Whether to refresh cache on access

    Returns:
        Decorated function with caching capabilities

    Example:
        @cache_read(key="user:{user_id}:profile", ttl=300)
        async def get_user_profile(user_id: int):
            return await fetch_profile(user_id)
    """
    ttl_val = validate_ttl(ttl)
    template = build_key_template(key)
    namespace = _alias() or ""
    # Cashews expects `tags` to be an iterable of (template) strings.
    # If no explicit tags are provided, default to tagging by the key template.
    # This enables the common pattern:
    #   @cache_read(key="thing:{id}")
    #   @cache_write(tags=["thing:{id}"])
    # where writes invalidate reads without requiring tags on every read.
    dynamic_tags_func: Callable[..., Iterable[str]] | None = None
    if tags is None:
        tags_param: Iterable[str] = (template,)
    elif callable(tags):
        # Preserve API surface area, but cashews doesn't accept callables here.
        # We'll attach tag mappings manually after each call.
        dynamic_tags_func = tags
        tags_param = ()
    else:
        tags_param = tags


    return _decorator


# Back-compatibility alias
cached = cache_read


# ---------- Cache Write Operations ----------


def cache_write(
    *,
    tags: Iterable[str] | Callable[..., Iterable[str]],
    recache: Iterable[RecacheSpec] | None = None,
    recache_max_concurrency: int = 5,
):
    """
    Cache invalidation decorator for write operations.

    This decorator invalidates cache tags after write operations and
    optionally recaches dependent data to warm the cache.

    Args:
        tags: Cache tags to invalidate (static list or callable)
        recache: Specifications for recaching operations
        recache_max_concurrency: Maximum concurrent recache operations

    Returns:
        Decorated function with cache invalidation

    Example:
        @cache_write(
            tags=["user:{user_id}"],
            recache=[recache(get_user_profile, include=["user_id"])]
        )
        async def update_user(user_id: int, data: dict):
            return await save_user(user_id, data)
    """


    return _decorator


# Back-compatibility alias
mutates = cache_write


# ---------- Re-exports for backward compatibility ----------

# Export all the classes and functions that were previously in this file
__all__ = [
    # Core decorators
    "cache_read",
    "cached",
    "cache_write",
    "mutates",
    # Initialization
    "init_cache",
    "init_cache_async",
    # Recaching
    "RecachePlan",
    "RecacheSpec",
    "recache",
    # Tag invalidation
    "invalidate_tags",
    # Resource management
    "Resource",
    "resource",
    "entity",
]
