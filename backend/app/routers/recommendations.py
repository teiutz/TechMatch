"""Personalized recommendation API endpoints."""

from typing import Annotated

from backend.app.dependencies import (
    CurrentSession,
    DatabaseSession,
)
from backend.app.schemas.recommendation import (
    RecommendationResponse,
)
from backend.app.services.interactions import get_feedback_ids
from backend.app.services.preferences import get_preferences
from backend.app.services.recommendations import (
    get_personalized_recommendations,
)
from fastapi import APIRouter, HTTPException, Query, Request

router = APIRouter(
    prefix="/api/recommendations",
    tags=["Recommendations"],
)


# ============================================================
# 1. Personalized Recommendations
# ============================================================


@router.get(
    "",
    response_model=RecommendationResponse,
)
def retrieve_recommendations(
    request: Request,
    db: DatabaseSession,
    session: CurrentSession,
    top_n: Annotated[int, Query(ge=1, le=50)] = 10,
):

    preferences = get_preferences(session)

    if preferences is None:
        raise HTTPException(
            status_code=409,
            detail="Complete the questionnaire before requesting recommendations.",
        )

    liked_ids, disliked_ids = get_feedback_ids(
        db=db,
        session_id=session.session_id,
    )

    return get_personalized_recommendations(
        products=request.app.state.products,
        feature_matrices=request.app.state.feature_matrices,
        preferences=preferences,
        liked_ids=liked_ids,
        disliked_ids=disliked_ids,
        top_n=top_n,
    )
