"""Questionnaire preference API endpoints."""

from fastapi import APIRouter

from backend.app.dependencies import (
    DatabaseSession,
    CurrentSession,
)
from backend.app.schemas.preferences import PreferencesRequest
from backend.app.services.preferences import (
    get_preferences,
    save_preferences,
)

from backend.app.schemas.preferences import (
    PreferenceOptionsResponse,
)

from backend.app.services.preferences import (
    get_preference_options,
)

router = APIRouter(
    prefix="/api/preferences",
    tags=["Preferences"],
)


# ============================================================
# 1. Retrieve Preferences
# ============================================================


@router.get(
    "",
    response_model=PreferencesRequest | None,
)
def retrieve_preferences(session: CurrentSession):

    return get_preferences(session)


# ============================================================
# 2. Save or Update Preferences
# ============================================================


@router.put(
    "",
    response_model=PreferencesRequest,
)
def update_preferences(
    preferences: PreferencesRequest,
    db: DatabaseSession,
    session: CurrentSession,
):

    return save_preferences(
        db=db,
        session=session,
        preferences=preferences,
    )


# ============================================================
# 3. Questionnaire Options
# ============================================================


@router.get(
    "/options",
    response_model=PreferenceOptionsResponse,
)
def retrieve_preference_options(
    db: DatabaseSession,
):

    return get_preference_options(db)
