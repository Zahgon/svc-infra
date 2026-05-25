from fastapi import Body, Depends, HTTPException, Query

from svc_infra.api.fastapi.auth.security import Identity
from svc_infra.api.fastapi.db.sql.session import SqlSessionDep

from .verify import MFAProof, verify_mfa_for_user


def RequireMFAIfEnabled(body_field: str = "mfa"):

    return Depends(_dep)
