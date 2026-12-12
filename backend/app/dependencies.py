"""Reusable FastAPI dependencies."""

from typing import Annotated, TypeAlias
from uuid import UUID

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import UserSession
from backend.app.services.sessions import get_session

# ============================================================
# 1. Database Dependency
# ============================================================

DatabaseSession: TypeAlias = Annotated[
    Session,
    Depends(get_db),
]


# ============================================================
# 2. Anonymous Session Dependency
# ============================================================


def get_current_session(
    db: DatabaseSession,
    session_id: Annotated[
        UUID,
        Header(alias="X-Session-ID"),
    ],
) -> UserSession:

    session = get_session(db, session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found.",
        )

    return session


CurrentSession: TypeAlias = Annotated[
    UserSession,
    Depends(get_current_session),
]
