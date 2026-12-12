"""Recommendation engine integration."""

import pandas as pd
from backend.app.recommenders.content_based import (
    recommend_similar_products,
)
from backend.app.recommenders.explanations import (
    explain_recommendation,
    explain_similar_product,
)
from backend.app.recommenders.hybrid import recommend_hybrid
from backend.app.schemas.preferences import PreferencesRequest
from backend.app.schemas.recommendation import (
    RecommendationResponse,
    RecommendedProduct,
)

# ============================================================
# 1. Recommendation Data Validation
# ============================================================


def validate_recommendation_data(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
) -> None:

    for device_type in ["Laptop", "Desktop"]:

        catalog_ids = set(
            products.loc[
                products["device_type"] == device_type,
                "product_id",
            ]
        )

        matrix_ids = set(feature_matrices[device_type].index)

        if catalog_ids != matrix_ids:
            raise ValueError(
                f"Product IDs do not match the " f"{device_type} feature matrix."
            )


# ============================================================
# 2. Similar Product Recommendations
# ============================================================


def get_similar_products(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    product_id: int,
    top_n: int = 10,
) -> RecommendationResponse:

    recommendations = recommend_similar_products(
        products=products,
        feature_matrices=feature_matrices,
        product_id=product_id,
        top_n=top_n,
    )

    recommendations["cb_score"] = recommendations["cb_score"].clip(0.0, 1.0)

    recommendations = recommendations.astype(object).where(
        recommendations.notna(),
        None,
    )

    items: list[RecommendedProduct] = []

    for record in recommendations.to_dict(orient="records"):

        record["recommendation_method"] = "content_based"

        product = RecommendedProduct.model_validate(record)

        product.explanations = explain_similar_product(
            product=product,
        )

        items.append(product)

    return RecommendationResponse(
        items=items,
        total=len(items),
    )


# ============================================================
# 3. Personalized Hybrid Recommendations
# ============================================================


def get_personalized_recommendations(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    preferences: PreferencesRequest,
    liked_ids: list[int],
    disliked_ids: list[int],
    top_n: int = 10,
) -> RecommendationResponse:

    recommendations = recommend_hybrid(
        products=products,
        feature_matrices=feature_matrices,
        kb_preferences=preferences.to_kb_preferences(),
        liked_ids=liked_ids,
        disliked_ids=disliked_ids,
        top_n=top_n,
    )

    # Convert missing values to JSON-compatible None
    recommendations = recommendations.astype(object).where(
        recommendations.notna(),
        None,
    )

    items: list[RecommendedProduct] = []

    for record in recommendations.to_dict(orient="records"):

        method = "hybrid" if record["cb_score"] is not None else "knowledge_based"

        record["recommendation_method"] = method

        product = RecommendedProduct.model_validate(record)

        product.explanations = explain_recommendation(
            product=product,
            preferences=preferences,
        )

        items.append(product)

    return RecommendationResponse(
        items=items,
        total=len(items),
    )
