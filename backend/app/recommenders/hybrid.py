"""
Hybrid Recommendation Engine.

Combines Knowledge-Based and Content-Based scores
to provide personalized product recommendations.

Mandatory user requirements are always respected.
When Content-Based scores are unavailable, the engine
falls back to Knowledge-Based scoring.

The engine operates independently of the API and database.
"""

import numpy as np
import pandas as pd

from backend.app.recommenders.knowledge_based import (
    recommend_kb,
)

from backend.app.recommenders.content_based import (
    calculate_personalized_scores,
    DEFAULT_DISLIKE_WEIGHT,
    DEFAULT_TOP_N,
)

# ============================================================
# 1. Configuration
# ============================================================

DEFAULT_KB_WEIGHT = 0.4
DEFAULT_CB_WEIGHT = 0.6

# ============================================================
# 2. Content-Based Candidate Scoring
# ============================================================


def add_cb_scores(
    candidates: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    liked_ids: list[int],
    disliked_ids: list[int],
    dislike_weight: float = DEFAULT_DISLIKE_WEIGHT,
) -> pd.DataFrame:
    """
    Attach Content-Based scores to eligible candidates.

    Each device category is scored independently.
    Unavailable CB scores remain NaN.
    """

    candidates = candidates.copy()

    candidates["cb_score"] = np.nan

    if candidates.empty or not liked_ids:
        return candidates

    for device_type, feature_matrix in feature_matrices.items():

        mask = candidates["device_type"] == device_type

        if not mask.any():
            continue

        scores = calculate_personalized_scores(
            feature_matrix=feature_matrix,
            liked_ids=liked_ids,
            disliked_ids=disliked_ids,
            dislike_weight=dislike_weight,
        )

        candidates.loc[mask, "cb_score"] = candidates.loc[mask, "product_id"].map(
            scores["cb_score"]
        )

    return candidates


# ============================================================
# 3. Hybrid Score Calculation
# ============================================================


def calculate_hybrid_scores(
    candidates: pd.DataFrame,
    kb_weight: float = DEFAULT_KB_WEIGHT,
    cb_weight: float = DEFAULT_CB_WEIGHT,
) -> pd.DataFrame:
    """
    Combine Knowledge-Based and Content-Based scores.

    When a CB score is unavailable, use the original
    Knowledge-Based score.
    """

    if (
        not np.isfinite([kb_weight, cb_weight]).all()
        or kb_weight < 0
        or cb_weight < 0
        or not np.isclose(kb_weight + cb_weight, 1.0)
    ):
        raise ValueError("Hybrid weights must be nonnegative and sum to 1.")

    candidates = candidates.copy()

    # Default to Knowledge-Based scoring.
    candidates["hybrid_score"] = candidates["kb_score"]

    # Identify candidates with available CB scores.
    mask = candidates["cb_score"].notna()

    # Combine scores where personalization is available.
    candidates.loc[mask, "hybrid_score"] = (
        kb_weight * candidates.loc[mask, "kb_score"]
        + cb_weight * candidates.loc[mask, "cb_score"]
    )

    return candidates


# ============================================================
# 4. Hybrid Recommendation Pipeline
# ============================================================


def recommend_hybrid(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    kb_preferences: dict,
    liked_ids: list[int] | None = None,
    disliked_ids: list[int] | None = None,
    kb_weight: float = DEFAULT_KB_WEIGHT,
    cb_weight: float = DEFAULT_CB_WEIGHT,
    dislike_weight: float = DEFAULT_DISLIKE_WEIGHT,
    top_n: int = DEFAULT_TOP_N,
) -> pd.DataFrame:
    """
    Generate hybrid product recommendations using
    questionnaire preferences and user interactions.

    Mandatory requirements are applied before personalization.
    Previously interacted products are excluded.
    """

    liked_ids = liked_ids or []
    disliked_ids = disliked_ids or []

    # 1. Generate eligible Knowledge-Based candidates.
    candidates = recommend_kb(
        products=products,
        **kb_preferences,
    )

    # 2. Exclude previously interacted products.
    interacted_ids = set(liked_ids) | set(disliked_ids)

    candidates = candidates.loc[~candidates["product_id"].isin(interacted_ids)].copy()

    # 3. Handle empty candidate sets.
    if candidates.empty:
        for column in ["kb_score", "cb_score", "hybrid_score"]:
            if column not in candidates.columns:
                candidates[column] = np.nan

        return candidates.reset_index(drop=True)

    # 4. Attach Content-Based scores.
    candidates = add_cb_scores(
        candidates=candidates,
        feature_matrices=feature_matrices,
        liked_ids=liked_ids,
        disliked_ids=disliked_ids,
        dislike_weight=dislike_weight,
    )

    # 5. Calculate final hybrid scores.
    candidates = calculate_hybrid_scores(
        candidates=candidates,
        kb_weight=kb_weight,
        cb_weight=cb_weight,
    )

    # 6. Rank and return the top recommendations.
    recommendations = candidates.sort_values(
        by=["hybrid_score", "price_ron", "product_id"],
        ascending=[False, True, True],
    )

    return recommendations.head(top_n).reset_index(drop=True)
