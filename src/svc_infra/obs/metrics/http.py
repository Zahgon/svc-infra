from __future__ import annotations

import time
from urllib.parse import urlparse

from ..settings import ObservabilitySettings
from .base import counter, histogram

_obs = ObservabilitySettings()

_http_client_total = counter(
    "http_client_requests_total",
    "Total HTTP client requests",
    labels=["host", "method", "code"],
)

_http_client_duration = histogram(
    "http_client_request_duration_seconds",
    "HTTP client request duration in seconds",
    labels=["host", "method"],
    buckets=_obs.METRICS_DEFAULT_BUCKETS,
)


def _host(url: str) -> str:
    try:
        return urlparse(url).netloc or "unknown"
    except Exception:
        return "unknown"


def instrument_requests():
    """Monkey-patch requests to capture counts/latency. Lightweight and safe."""
    import requests

    _orig = requests.sessions.Session.request


    requests.sessions.Session.request = _wrapped  # type: ignore[method-assign]


def instrument_httpx():
    import httpx

    _orig_sync = httpx.Client.send
    _orig_async = httpx.AsyncClient.send

    def _wrap_sync_send(send):

        return _wrapped


    httpx.Client.send = _wrap_sync_send(_orig_sync)  # type: ignore[method-assign]
    httpx.AsyncClient.send = _wrapped_async  # type: ignore[method-assign]
