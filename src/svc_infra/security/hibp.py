from __future__ import annotations

import hashlib
import logging
import time
from dataclasses import dataclass

from svc_infra.http import new_httpx_client

logger = logging.getLogger(__name__)


def sha1_hex(data: str) -> str:
    # Security: B324 skip justified - HIBP API requires SHA1 for k-anonymity
    # range queries. This is the API specification, not a security weakness.
    return hashlib.sha1(data.encode("utf-8")).hexdigest().upper()


@dataclass
class CacheEntry:
    body: str
    expires_at: float


class HIBPClient:
    """Minimal HaveIBeenPwned range API client with simple in-memory cache.

    - Uses k-anonymity range query: send first 5 chars of SHA1 hash, receive suffix list.
    - Caches prefix responses for TTL to avoid repeated network calls.
    - Synchronous implementation to allow use in sync validators.
    """

    def __init__(
        self,
        *,
        base_url: str = "https://api.pwnedpasswords.com",
        ttl_seconds: int = 3600,
        timeout: float = 5.0,
        user_agent: str = "svc-infra/hibp",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.ttl_seconds = ttl_seconds
        self.timeout = timeout
        self.user_agent = user_agent
        self._cache: dict[str, CacheEntry] = {}
        # Use central factory for consistent defaults; retain explicit timeout override
        self._http = new_httpx_client(
            timeout_seconds=self.timeout,
            headers={"User-Agent": self.user_agent},
        )






__all__ = ["HIBPClient", "sha1_hex"]
