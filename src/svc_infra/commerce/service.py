"""Commerce service facade.

Wraps a ``CommerceProvider`` with operational concerns:
- Structured logging on every call
- Graceful ``NotImplementedError`` surfacing
- Provider resolution via the registry
- Consistent error context

This is the primary public API. Consumers import ``CommerceService`` and call
its namespaced methods (``svc.products.list()``, ``svc.orders.get()``).
"""

from __future__ import annotations

from typing import Any

from svc_infra.logging import get_logger

from .provider.base import CommerceProvider
from .provider.registry import get_commerce_registry
from .schemas import (
    Customer,
    CustomerUpsertIn,
    FulfillmentCreateIn,
    FulfillmentOut,
    InventoryAdjustIn,
    InventoryLevel,
    Order,
    OrderListFilter,
    Product,
    ProductListFilter,
    ProductUpsertIn,
    WebhookEventIn,
    WebhookEventOut,
)
from .settings import get_commerce_settings

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Capability namespaces
# ---------------------------------------------------------------------------


class _ProductOps:
    """Product operations namespace."""

    def __init__(self, adapter: CommerceProvider) -> None:
        self._a = adapter


    async def get(self, provider_id: str) -> Product:
        logger.debug("commerce.products.get", extra={"provider_id": provider_id})
        return await self._a.get_product(provider_id)


    async def delete(self, provider_id: str) -> None:
        logger.debug("commerce.products.delete", extra={"provider_id": provider_id})
        return await self._a.delete_product(provider_id)


class _InventoryOps:
    """Inventory operations namespace."""

    def __init__(self, adapter: CommerceProvider) -> None:
        self._a = adapter

    async def get(self, provider_variant_id: str) -> InventoryLevel:
        logger.debug(
            "commerce.inventory.get",
            extra={"provider_variant_id": provider_variant_id},
        )
        return await self._a.get_inventory(provider_variant_id)



class _OrderOps:
    """Order operations namespace."""

    def __init__(self, adapter: CommerceProvider) -> None:
        self._a = adapter


    async def get(self, provider_id: str) -> Order:
        logger.debug("commerce.orders.get", extra={"provider_id": provider_id})
        return await self._a.get_order(provider_id)

    async def cancel(self, provider_id: str, *, reason: str | None = None) -> Order:
        logger.debug(
            "commerce.orders.cancel",
            extra={"provider_id": provider_id, "reason": reason},
        )
        return await self._a.cancel_order(provider_id, reason=reason)

    async def close(self, provider_id: str) -> Order:
        logger.debug("commerce.orders.close", extra={"provider_id": provider_id})
        return await self._a.close_order(provider_id)


class _FulfillmentOps:
    """Fulfillment operations namespace."""

    def __init__(self, adapter: CommerceProvider) -> None:
        self._a = adapter

    async def create(self, data: FulfillmentCreateIn) -> FulfillmentOut:
        logger.debug(
            "commerce.fulfillment.create",
            extra={"order_provider_id": data.order_provider_id},
        )
        return await self._a.create_fulfillment(data)


class _CustomerOps:
    """Customer operations namespace."""

    def __init__(self, adapter: CommerceProvider) -> None:
        self._a = adapter

    async def get(self, provider_id: str) -> Customer | None:
        logger.debug("commerce.customers.get", extra={"provider_id": provider_id})
        return await self._a.get_customer(provider_id)



# ---------------------------------------------------------------------------
# Service facade
# ---------------------------------------------------------------------------


class CommerceService:
    """Unified commerce service facade.

    Usage::

        svc = CommerceService.from_settings(provider="shopify")
        products, cursor = await svc.products.list(limit=20)
        order = await svc.orders.get("12345")

    Or with explicit adapter::

        svc = CommerceService(adapter=my_adapter)
    """

    def __init__(
        self,
        *,
        adapter: CommerceProvider | None = None,
        provider_name: str | None = None,
    ) -> None:
        if adapter is not None:
            self._adapter = adapter
        else:
            name = (provider_name or get_commerce_settings().default_provider).lower()
            try:
                self._adapter = get_commerce_registry().get(name)
            except RuntimeError as exc:
                raise RuntimeError(
                    f"Cannot create CommerceService: {exc}. "
                    "Register a provider first or pass an explicit adapter."
                ) from exc

        # Expose capability namespaces
        self.products = _ProductOps(self._adapter)
        self.inventory = _InventoryOps(self._adapter)
        self.orders = _OrderOps(self._adapter)
        self.fulfillment = _FulfillmentOps(self._adapter)
        self.customers = _CustomerOps(self._adapter)

    @classmethod
    def from_settings(
        cls,
        *,
        provider: str | None = None,
    ) -> CommerceService:
        """Create a service using the provider registry + env-based settings."""
        pass

    @property
    def provider_name(self) -> str:
        """Return the name of the underlying provider."""
        pass

    async def verify_webhook(self, event: WebhookEventIn) -> WebhookEventOut:
        """Verify and parse a webhook using the underlying provider."""
        logger.debug(
            "commerce.webhook.verify",
            extra={"provider": event.provider, "topic": event.topic},
        )
        return await self._adapter.verify_and_parse_webhook(event)

    async def raw_request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        params: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Pass-through to the provider's escape-hatch raw request."""
        pass
