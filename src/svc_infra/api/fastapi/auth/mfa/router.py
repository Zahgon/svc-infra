from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, cast

import pyotp
from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from fastapi_users import FastAPIUsers
from sqlalchemy import select
from starlette.responses import JSONResponse

from svc_infra.api.fastapi.auth.mfa.pre_auth import get_mfa_pre_jwt_writer
from svc_infra.api.fastapi.auth.sender import get_sender
from svc_infra.api.fastapi.auth.session_tokens import build_session_token_response
from svc_infra.api.fastapi.auth.settings import get_auth_settings
from svc_infra.api.fastapi.db.sql.session import SqlSessionDep
from svc_infra.api.fastapi.dual.protected import user_router
from svc_infra.api.fastapi.dual.public import public_router
from svc_infra.api.fastapi.dual.router import DualAPIRouter

from ...paths.auth import (
    MFA_CONFIRM_PATH,
    MFA_DISABLE_PATH,
    MFA_REGENERATE_RECOVERY_PATH,
    MFA_SEND_CODE_PATH,
    MFA_START_PATH,
    MFA_STATUS_PATH,
    MFA_VERIFY_PATH,
)
from .models import (
    EMAIL_OTP_STORE,
    ConfirmSetupIn,
    DisableMFAIn,
    MFAStatusOut,
    RecoveryCodesOut,
    SendEmailCodeIn,
    SendEmailCodeOut,
    StartSetupOut,
    VerifyMFAIn,
)
from .utils import (
    _gen_numeric_code,
    _gen_recovery_codes,
    _hash,
    _now_utc_ts,
    _qr_svg_from_uri,
    _random_base32,
)


# ---- Router factory ----
def mfa_router(
    *,
    user_model: type,
    get_strategy,  # from get_fastapi_users()
    fapi: FastAPIUsers,
) -> APIRouter:
    u = user_router()
    p = public_router()

    # Resolve current user via cookie OR bearer, using fastapi-users v10 strategy.read_token(..., user_manager)








    router = DualAPIRouter()
    router.include_router(u)
    router.include_router(p)
    return router
