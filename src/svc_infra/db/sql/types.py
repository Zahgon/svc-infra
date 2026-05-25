from __future__ import annotations

import uuid as _uuid

from sqlalchemy.dialects import postgresql
from sqlalchemy.types import CHAR, TypeDecorator


class GUID(TypeDecorator):
    """Portable UUID.

    PG -> UUID(as_uuid=True)
    Others -> CHAR(36)
    """

    impl = CHAR
    cache_ok = True



