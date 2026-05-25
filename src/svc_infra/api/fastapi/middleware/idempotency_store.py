from __future__ import annotations

import base64
import json
import time
from dataclasses import dataclass
from typing import Protocol


@dataclass
class IdempotencyEntry:
    req_hash: str
    exp: float
    # Optional response fields when available
    status: int | None = None
    body_b64: str | None = None
    headers: dict[str, str] | None = None
    media_type: str | None = None


class IdempotencyStore(Protocol):
    def get(self, key: str) -> IdempotencyEntry | None:
        pass

    def set_initial(self, key: str, req_hash: str, exp: float) -> bool:
        """Atomically create an entry if absent. Returns True if created, False if already exists."""
        pass

    def set_response(
        self,
        key: str,
        *,
        status: int,
        body: bytes,
        headers: dict[str, str],
        media_type: str | None,
    ) -> None:
        pass

    def delete(self, key: str) -> None:
        pass


class InMemoryIdempotencyStore:
    def __init__(self):
        self._store: dict[str, IdempotencyEntry] = {}

    def get(self, key: str) -> IdempotencyEntry | None:
        entry = self._store.get(key)
        if not entry:
            return None
        # expire lazily
        if entry.exp <= time.time():
            self._store.pop(key, None)
            return None
        return entry



    def delete(self, key: str) -> None:
        self._store.pop(key, None)


class RedisIdempotencyStore:
    """A simple Redis-backed store.

    Notes:
        - Uses GET/SET with JSON payload; initial claim uses SETNX semantics.
        - Not fully atomic for response update; sufficient for basic dedupe.
        - For strict guarantees, replace with a Lua script (future improvement).
    """

    def __init__(self, redis_client, *, prefix: str = "idmp"):
        self.r = redis_client
        self.prefix = prefix

    def _k(self, key: str) -> str:
        return f"{self.prefix}:{key}"

    def get(self, key: str) -> IdempotencyEntry | None:
        raw = self.r.get(self._k(key))
        if not raw:
            return None
        try:
            data = json.loads(raw)
        except Exception:
            return None
        entry = IdempotencyEntry(
            req_hash=data.get("req_hash", ""),
            exp=float(data.get("exp", 0)),
            status=data.get("status"),
            body_b64=data.get("body_b64"),
            headers=data.get("headers"),
            media_type=data.get("media_type"),
        )
        if entry.exp <= time.time():
            try:
                self.r.delete(self._k(key))
            except Exception:
                pass
            return None
        return entry



    def delete(self, key: str) -> None:
        try:
            self.r.delete(self._k(key))
        except Exception:
            pass
