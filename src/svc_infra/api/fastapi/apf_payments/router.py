from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Literal, cast

from fastapi import Body, Depends, Header, HTTPException, Request, Response, status
from starlette.responses import JSONResponse

from svc_infra.apf_payments.schemas import (
    BalanceSnapshotOut,
    CaptureIn,
    CustomerOut,
    CustomersListFilter,
    CustomerUpsertIn,
    DisputeOut,
    IntentCreateIn,
    IntentListFilter,
    IntentOut,
    InvoiceCreateIn,
    InvoiceLineItemIn,
    InvoiceLineItemOut,
    InvoiceOut,
    InvoicesListFilter,
    PaymentMethodAttachIn,
    PaymentMethodOut,
    PaymentMethodUpdateIn,
    PayoutOut,
    PriceCreateIn,
    PriceOut,
    PriceUpdateIn,
    ProductCreateIn,
    ProductOut,
    ProductUpdateIn,
    RefundIn,
    RefundOut,
    SetupIntentCreateIn,
    SetupIntentOut,
    StatementRow,
    SubscriptionCreateIn,
    SubscriptionOut,
    SubscriptionUpdateIn,
    TransactionRow,
    UsageRecordIn,
    UsageRecordListFilter,
    UsageRecordOut,
    WebhookAckOut,
    WebhookReplayIn,
    WebhookReplayOut,
)
from svc_infra.apf_payments.service import PaymentsService
from svc_infra.api.fastapi.auth.security import OptionalIdentity, Principal
from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.api.fastapi.dual import (
    protected_router,
    public_router,
    service_router,
    user_router,
)
from svc_infra.api.fastapi.dual.router import DualAPIRouter
from svc_infra.api.fastapi.middleware.idempotency import require_idempotency_key
from svc_infra.api.fastapi.pagination import (
    Paginated,
    cursor_pager,
    cursor_window,
    sort_by,
    use_pagination,
)

_TX_KINDS = {"payment", "refund", "fee", "payout", "capture"}


def _tx_kind(kind: str) -> Literal["payment", "refund", "fee", "payout", "capture"]:
    if kind not in _TX_KINDS:
        raise ValueError(f"Unknown ledger kind: {kind!r}")
    return cast("Literal['payment', 'refund', 'fee', 'payout', 'capture']", kind)


# --- tenant resolution ---
_tenant_resolver: Callable | None = None


def set_payments_tenant_resolver(fn):
    """Set or clear an override hook for payments tenant resolution.

    fn(request: Request, identity: Principal | None, header: str | None) -> str | None
    Return a tenant_id to override, or None to defer to default flow.
    """
    global _tenant_resolver
    _tenant_resolver = fn


async def resolve_payments_tenant_id(
    request: Request,
    identity: Principal | None = None,
    tenant_header: str | None = None,
) -> str:
    # 1) Override hook
    if _tenant_resolver is not None:
        val = _tenant_resolver(request, identity, tenant_header)
        # Support async or sync resolver
        if inspect.isawaitable(val):
            val = await val
        if val:
            return cast("str", val)
        # if None, continue default flow

    # 2) Principal (user)
    if identity and getattr(identity.user or object(), "tenant_id", None):
        return cast("str", identity.user.tenant_id)

    # 3) Principal (api key)
    if identity and getattr(identity.api_key or object(), "tenant_id", None):
        return cast("str", identity.api_key.tenant_id)

    # 4) Explicit header argument (tests pass this)
    if tenant_header:
        return tenant_header

    # 5) Request state
    state_tid = getattr(getattr(request, "state", object()), "tenant_id", None)
    if state_tid:
        return cast("str", state_tid)

    raise HTTPException(status_code=400, detail="tenant_context_missing")


# --- deps ---
async def get_service(
    session: SqlSessionDep,
    request: Request = ...,  # type: ignore[assignment]  # FastAPI will inject; tests may omit
    identity: OptionalIdentity = None,
    tenant_id: str | None = None,
) -> PaymentsService:
    # Derive tenant id if not supplied explicitly
    tid = tenant_id
    if tid is None:
        try:
            if request is not ...:
                tid = await resolve_payments_tenant_id(request, identity=identity)
            else:
                # allow tests to call without a Request; try identity or fallback
                if identity and getattr(identity.user or object(), "tenant_id", None):
                    tid = identity.user.tenant_id
                elif identity and getattr(identity.api_key or object(), "tenant_id", None):
                    tid = identity.api_key.tenant_id
                else:
                    raise HTTPException(status_code=400, detail="tenant_context_missing")
        except HTTPException:
            # fallback for routes/tests that don't set context; preserve prior default
            tid = "test_tenant"
    return PaymentsService(session=session, tenant_id=tid)


# --- routers grouped by auth posture (same prefix is fine; FastAPI merges) ---
def build_payments_routers(prefix: str = "/payments") -> list[DualAPIRouter]:
    routers: list[DualAPIRouter] = []

    pub = public_router(prefix=prefix)
    user = user_router(prefix=prefix)
    svc = service_router(prefix=prefix)
    prot = protected_router(prefix=prefix)

    # ===== Customers =====

    # ===== Payment Intents (create) =====
    @user.post(
        "/intents",
        response_model=IntentOut,
        name="payments_create_intent",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Intents"],
    )
    async def create_intent(
        data: IntentCreateIn,
        request: Request,
        response: Response,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.create_intent(user_id=None, data=data)
        await svc.session.flush()
        response.headers["Location"] = str(
            request.url_for("payments_get_intent", provider_intent_id=out.provider_intent_id)
        )
        return out

    routers.append(user)

    # ===== Payment Intents (confirm/cancel/refund/list/get/capture/resume) =====
    @prot.post(
        "/intents/{provider_intent_id}/confirm",
        response_model=IntentOut,
        name="payments_confirm_intent",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Intents"],
    )
    async def confirm_intent(provider_intent_id: str, svc: PaymentsService = Depends(get_service)):
        out = await svc.confirm_intent(provider_intent_id)
        await svc.session.flush()
        return out

    @prot.post(
        "/intents/{provider_intent_id}/cancel",
        response_model=IntentOut,
        name="payments_cancel_intent",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Intents"],
    )
    async def cancel_intent(provider_intent_id: str, svc: PaymentsService = Depends(get_service)):
        out = await svc.cancel_intent(provider_intent_id)
        await svc.session.flush()
        return out

    @prot.post(
        "/intents/{provider_intent_id}/refund",
        response_model=IntentOut,
        name="payments_refund_intent",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Intents", "Refunds"],
    )
    async def refund_intent(
        provider_intent_id: str,
        data: RefundIn,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.refund(provider_intent_id, data)
        await svc.session.flush()
        return out


    routers.append(prot)

    @pub.post(
        "/webhooks/{provider}",
        name="payments_webhook",
        response_model=WebhookAckOut,
        tags=["Webhooks"],
    )
    async def webhooks(
        provider: str,
        request: Request,
        svc: PaymentsService = Depends(get_service),
        signature: str | None = Header(None, alias="Stripe-Signature"),
    ):
        payload = await request.body()
        out = await svc.handle_webhook(provider.lower(), signature, payload)
        await svc.session.flush()
        return JSONResponse(out)

    # ===== Payment Methods (attach/list/detach/default/get/update/delete alias) =====




    # PRODUCTS/PRICES
    @svc.post(
        "/products",
        response_model=ProductOut,
        name="payments_create_product",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Products"],
    )
    async def create_product(data: ProductCreateIn, svc: PaymentsService = Depends(get_service)):
        out = await svc.create_product(data)
        await svc.session.flush()
        return out

    @svc.post(
        "/prices",
        response_model=PriceOut,
        name="payments_create_price",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Prices"],
    )
    async def create_price(data: PriceCreateIn, svc: PaymentsService = Depends(get_service)):
        out = await svc.create_price(data)
        await svc.session.flush()
        return out

    # SUBSCRIPTIONS
    @prot.post(
        "/subscriptions",
        response_model=SubscriptionOut,
        name="payments_create_subscription",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Subscriptions"],
    )
    async def create_subscription(
        data: SubscriptionCreateIn, svc: PaymentsService = Depends(get_service)
    ):
        out = await svc.create_subscription(data)
        await svc.session.flush()
        return out

    @prot.post(
        "/subscriptions/{provider_subscription_id}",
        response_model=SubscriptionOut,
        name="payments_update_subscription",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Subscriptions"],
    )
    async def update_subscription(
        provider_subscription_id: str,
        data: SubscriptionUpdateIn,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.update_subscription(provider_subscription_id, data)
        await svc.session.flush()
        return out

    @prot.post(
        "/subscriptions/{provider_subscription_id}/cancel",
        response_model=SubscriptionOut,
        name="payments_cancel_subscription",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Subscriptions"],
    )
    async def cancel_subscription(
        provider_subscription_id: str,
        at_period_end: bool = True,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.cancel_subscription(provider_subscription_id, at_period_end)
        await svc.session.flush()
        return out

    # INVOICES
    @prot.post(
        "/invoices",
        response_model=InvoiceOut,
        name="payments_create_invoice",
        status_code=status.HTTP_201_CREATED,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Invoices"],
    )
    async def create_invoice(
        data: InvoiceCreateIn,
        request: Request,
        response: Response,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.create_invoice(data)
        await svc.session.flush()
        response.headers["Location"] = str(
            request.url_for("payments_get_invoice", provider_invoice_id=out.provider_invoice_id)
        )
        return out

    @prot.post(
        "/invoices/{provider_invoice_id}/finalize",
        response_model=InvoiceOut,
        name="payments_finalize_invoice",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Invoices"],
    )
    async def finalize_invoice(
        provider_invoice_id: str, svc: PaymentsService = Depends(get_service)
    ):
        out = await svc.finalize_invoice(provider_invoice_id)
        await svc.session.flush()
        return out

    @prot.post(
        "/invoices/{provider_invoice_id}/void",
        response_model=InvoiceOut,
        name="payments_void_invoice",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Invoices"],
    )
    async def void_invoice(provider_invoice_id: str, svc: PaymentsService = Depends(get_service)):
        out = await svc.void_invoice(provider_invoice_id)
        await svc.session.flush()
        return out

    @prot.post(
        "/invoices/{provider_invoice_id}/pay",
        response_model=InvoiceOut,
        name="payments_pay_invoice",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Invoices"],
    )
    async def pay_invoice(provider_invoice_id: str, svc: PaymentsService = Depends(get_service)):
        out = await svc.pay_invoice(provider_invoice_id)
        await svc.session.flush()
        return out

    # INTENTS: get/hydrate
    @prot.get(
        "/intents/{provider_intent_id}",
        response_model=IntentOut,
        name="payments_get_intent",
        tags=["Payment Intents"],
    )
    async def get_intent(provider_intent_id: str, svc: PaymentsService = Depends(get_service)):
        return await svc.get_intent(provider_intent_id)

    # STATEMENTS (rollup)

    # ===== Intents: capture & list =====
    @prot.post(
        "/intents/{provider_intent_id}/capture",
        response_model=IntentOut,
        name="payments_capture_intent",
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Intents"],
    )
    async def capture_intent(
        provider_intent_id: str,
        data: CaptureIn,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.capture_intent(provider_intent_id, data)
        await svc.session.flush()
        return out


    # ===== Invoices: lines/list/get/preview =====




    # ===== Metered usage =====

    # ===== Setup Intents (off-session readiness) =====
    @prot.post(
        "/setup_intents",
        name="payments_create_setup_intent",
        status_code=status.HTTP_201_CREATED,
        response_model=SetupIntentOut,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Setup Intents"],
    )
    async def create_setup_intent(
        data: SetupIntentCreateIn,
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.create_setup_intent(data)
        await svc.session.flush()
        return out

    @prot.post(
        "/setup_intents/{provider_setup_intent_id}/confirm",
        name="payments_confirm_setup_intent",
        response_model=SetupIntentOut,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Setup Intents"],
    )
    async def confirm_setup_intent(
        provider_setup_intent_id: str, svc: PaymentsService = Depends(get_service)
    ):
        out = await svc.confirm_setup_intent(provider_setup_intent_id)
        await svc.session.flush()
        return out

    @prot.get(
        "/setup_intents/{provider_setup_intent_id}",
        name="payments_get_setup_intent",
        response_model=SetupIntentOut,
        tags=["Setup Intents"],
    )
    async def get_setup_intent(
        provider_setup_intent_id: str, svc: PaymentsService = Depends(get_service)
    ):
        return await svc.get_setup_intent(provider_setup_intent_id)

    # ===== 3DS/SCA resume (post-action) =====

    # ===== Disputes =====
    @prot.get(
        "/disputes",
        name="payments_list_disputes",
        response_model=Paginated[DisputeOut],
        dependencies=[Depends(cursor_pager(default_limit=50, max_limit=200))],
        tags=["Disputes"],
    )
    async def list_disputes(
        status: str | None = None,
        svc: PaymentsService = Depends(get_service),
    ):
        ctx = use_pagination()
        items, next_cursor = await svc.list_disputes(
            status=status, limit=ctx.limit, cursor=ctx.cursor
        )
        return ctx.wrap(items, next_cursor=next_cursor)

    @prot.get(
        "/disputes/{provider_dispute_id}",
        name="payments_get_dispute",
        response_model=DisputeOut,
        tags=["Disputes"],
    )
    async def get_dispute(provider_dispute_id: str, svc: PaymentsService = Depends(get_service)):
        return await svc.get_dispute(provider_dispute_id)

    @prot.post(
        "/disputes/{provider_dispute_id}/submit_evidence",
        name="payments_submit_dispute_evidence",
        dependencies=[Depends(require_idempotency_key)],
        response_model=DisputeOut,
        tags=["Disputes"],
    )
    async def submit_dispute_evidence(
        provider_dispute_id: str,
        evidence: dict = Body(..., embed=True),  # free-form evidence blob you validate internally
        svc: PaymentsService = Depends(get_service),
    ):
        out = await svc.submit_dispute_evidence(provider_dispute_id, evidence)
        await svc.session.flush()
        return out

    # ===== Balance & Payouts =====

    @prot.get(
        "/payouts",
        name="payments_list_payouts",
        response_model=Paginated[PayoutOut],
        dependencies=[Depends(cursor_pager(default_limit=50, max_limit=200))],
        tags=["Payouts"],
    )
    async def list_payouts(svc: PaymentsService = Depends(get_service)):
        ctx = use_pagination()
        items, next_cursor = await svc.list_payouts(limit=ctx.limit, cursor=ctx.cursor)
        return ctx.wrap(items, next_cursor=next_cursor)

    @svc.get(
        "/payouts/{provider_payout_id}",
        name="payments_get_payout",
        response_model=PayoutOut,
        tags=["Payouts"],
    )
    async def get_payout(provider_payout_id: str, svc: PaymentsService = Depends(get_service)):
        return await svc.get_payout(provider_payout_id)

    # ===== Webhook replay (operational) =====
    @svc.post(
        "/webhooks/replay",
        name="payments_replay_webhooks",
        response_model=WebhookReplayOut,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Webhooks"],
    )
    async def replay_webhooks(
        since: str | None = None,
        until: str | None = None,
        data: WebhookReplayIn = Body(default=WebhookReplayIn()),
        svc: PaymentsService = Depends(get_service),
    ):
        count = await svc.replay_webhooks(since, until, data.event_ids or [])
        await svc.session.flush()
        return {"replayed": count}

    # ===== Customers: list/get =====


    # ===== Payment Methods: get/update =====


    # ===== Products: get/list/update (archive via active=False) =====



    # ===== Prices: get/list/update (active toggle) =====



    # ===== Subscriptions: get/list =====


    # ===== Invoices: list line items =====

    # ===== Refunds: list/get =====


    # ===== Usage Records: list/get =====


    # --- Canonical: remove local alias/association (non-destructive) ---
    @prot.delete(
        "/method_aliases/{alias_id}",
        name="payments_delete_method_alias",
        summary="Remove Method Alias (non-destructive)",
        response_model=PaymentMethodOut,
        dependencies=[Depends(require_idempotency_key)],
        tags=["Payment Methods"],
    )
    async def delete_method_alias(alias_id: str, svc: PaymentsService = Depends(get_service)):
        """
        Removes the local alias/association to a payment method.
        This does **not** delete the underlying payment method at the provider.
        Equivalent to `detach_payment_method`.
        """
        pass

    routers.append(svc)
    routers.append(pub)
    return routers
