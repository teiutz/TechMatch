"""Recommendation API response schemas."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

from backend.app.schemas.product import ProductResponse

# ============================================================
# 1. Recommendation Types and Scores
# ============================================================

RecommendationMethod = Literal[
    "knowledge_based",
    "content_based",
    "hybrid",
]

RecommendationScore = Annotated[
    float,
    Field(ge=0.0, le=1.0),
]


# ============================================================
# 2. Recommended Product
# ============================================================


class RecommendedProduct(ProductResponse):

    kb_score: RecommendationScore | None = None
    cb_score: RecommendationScore | None = None
    hybrid_score: RecommendationScore | None = None

    recommendation_method: RecommendationMethod

    explanations: list[str] = Field(default_factory=list)


# ============================================================
# 3. Recommendation Response
# ============================================================


class RecommendationResponse(BaseModel):

    items: list[RecommendedProduct]

    total: int
