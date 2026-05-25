from __future__ import annotations

from pydantic import BaseModel, field_validator, model_validator


class Contact(BaseModel):
    name: str | None = None
    email: str | None = None
    url: str | None = None


class License(BaseModel):
    name: str | None = None
    url: str | None = None


class ServiceInfo(BaseModel):
    """OpenAPI service metadata configuration.

    Defines the top-level service information for OpenAPI documentation
    including name, version, description, contact, and license details.
    """

    name: str = "Service Infrastructure App"
    release: str = "0.1.0"
    description: str | None = None
    terms_of_service: str | None = None
    contact: Contact | None = None
    license: License | None = None


class VersionInfo(BaseModel):
    # All optional; only fields you set will override the base ServiceInfo.
    title: str | None = None  # overrides info.title
    version_label: str | None = None  # overrides info.version (label only)
    description: str | None = None
    terms_of_service: str | None = None
    contact: Contact | None = None
    license: License | None = None


class APIVersionSpec(BaseModel):
    tag: str | int = "v0"
    routers_package: str | None = None
    public_base_url: str | None = None  # None -> relative "/vN"
    docs: bool | None = None
    include_api_key: bool | None = None  # per-version auth toggle

    # NEW: single, cohesive override object
    info: VersionInfo | None = None

    # ---- Back-compat shim (optional): map old per-field overrides into info ----
    # If you want to keep supporting the old fields for a while:
    description: str | None = None
    terms_of_service: str | None = None
    contact: Contact | None = None
    license: License | None = None


