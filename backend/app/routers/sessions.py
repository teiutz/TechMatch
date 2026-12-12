"""Anonymous session API endpoints."""

from fastapi import APIRouter, Response, status

from backend.app.dependencies import (
    DatabaseSession,
    CurrentSession,
)
from backend.app.schemas.session import SessionResponse
from backend.app.services.sessions import (
    create_session,
    delete_session,
)

router = APIRouter(
    prefix="/api/sessions",
    tags=["Sessions"],
)


# ============================================================
# 1. Create Anonymous Session
# ============================================================


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_anonymous_session(db: DatabaseSession):

    return create_session(db)


# ============================================================
# 2. Retrieve Current Session
# ============================================================


@router.get(
    "/current",
    response_model=SessionResponse,
)
def retrieve_current_session(session: CurrentSession):

    return session


# ============================================================
# 3. Delete Current Session
# ============================================================


@router.delete(
    "/current",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_current_session(
    db: DatabaseSession,
    session: CurrentSession,
):

    delete_session(db, session)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT,
    )
