"""Email notification channel."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any
from uuid import UUID

from .base import NotificationChannel

logger = logging.getLogger(__name__)


class EmailChannel(NotificationChannel):
    """Email notification channel.

    Uses svc_infra.email infrastructure for delivery. Requires either:
    1. Email address in data["_email"]
    2. A get_user_email callback function

    Email is built from the notification title/body with optional
    action button for action_url.
    """

    name = "email"

    def __init__(
        self,
        get_user_email: Callable[[UUID], str | None] | None = None,
    ) -> None:
        """Initialize email channel.

        Args:
            get_user_email: Optional async callback to lookup user email by ID.
        """
        self._get_user_email = get_user_email

    async def deliver(
        self,
        user_id: UUID,
        notification_id: UUID,
        type: str,
        title: str,
        body: str,
        data: dict[str, Any],
        action_url: str | None = None,
    ) -> bool:
        """Send notification via email."""
        pass

    def _build_html(self, title: str, body: str, action_url: str | None) -> str:
        """Build HTML email from notification content."""
        pass

    async def is_available(self) -> bool:
        """Email channel is available if svc_infra.email is configured."""
        pass
