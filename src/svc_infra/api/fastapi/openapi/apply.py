from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter


def apply_default_security(router: APIRouter, *, default_security: list[dict] | None) -> None:
    if default_security is None:
        return
    original_add = router.add_api_route


    router.add_api_route = _wrapped_add_api_route  # type: ignore[method-assign]


def apply_default_responses(router: APIRouter, defaults: dict[int, dict]) -> None:
    original_add = router.add_api_route

    def _only_ref(obj: dict) -> dict:
        # If someone passed {"description": "...", "$ref": "..."} normalize to only {"$ref": "..."}
        return {"$ref": obj["$ref"]} if isinstance(obj, dict) and "$ref" in obj else obj


    router.add_api_route = _wrapped_add_api_route  # type: ignore[method-assign]
