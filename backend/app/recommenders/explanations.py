"""Rule-based explanations for product recommendations."""

from backend.app.schemas.preferences import PreferencesRequest
from backend.app.schemas.recommendation import RecommendedProduct

# ============================================================
# 1. Personalized Recommendation Explanations
# ============================================================


def explain_recommendation(
    product: RecommendedProduct,
    preferences: PreferencesRequest,
) -> list[str]:

    explanations: list[str] = []

    # Budget
    if preferences.budget is not None:

        if product.price_ron <= preferences.budget:
            explanations.append("Within your specified budget.")

        elif product.price_ron <= (
            preferences.budget * (1 + preferences.budget_flexibility)
        ):
            explanations.append("Within your allowed budget flexibility.")

    # RAM
    if (
        preferences.preferred_ram is not None
        and product.ram_gb >= preferences.preferred_ram
    ):
        explanations.append(
            f"Meets your preferred RAM capacity " f"with {product.ram_gb} GB."
        )

    # Storage
    if (
        preferences.preferred_storage is not None
        and product.storage_gb >= preferences.preferred_storage
    ):
        explanations.append(
            f"Meets your preferred storage capacity " f"with {product.storage_gb} GB."
        )

    # VRAM
    if (
        preferences.preferred_vram is not None
        and product.gpu_vram_gb is not None
        and product.gpu_vram_gb >= preferences.preferred_vram
    ):
        explanations.append(
            f"Meets your preferred graphics memory capacity "
            f"with {product.gpu_vram_gb:g} GB of VRAM."
        )

    # Preferred brand
    if product.brand in preferences.categorical_preferences.brand:
        explanations.append(
            f"Matches your preferred brand: " f"{product.brand.title()}."
        )

    # Preferred operating system
    if product.os_type in preferences.categorical_preferences.os_type:
        explanations.append(
            f"Matches your preferred operating system: " f"{product.os_type}."
        )

    # Knowledge-Based score
    if product.kb_score is not None:
        explanations.append(
            f"Achieves a preference matching score " f"of {product.kb_score:.0%}."
        )

    # Content-Based personalization
    if product.recommendation_method == "hybrid" and product.cb_score is not None:
        explanations.append(
            f"Achieves a personalized content-based score "
            f"of {product.cb_score:.0%} based on your feedback."
        )

    return explanations


# ============================================================
# 2. Similar Product Explanations
# ============================================================


def explain_similar_product(
    product: RecommendedProduct,
) -> list[str]:

    explanations: list[str] = []

    if product.cb_score is not None:
        explanations.append(
            f"Has a feature similarity score of "
            f"{product.cb_score:.0%} compared to "
            f"the selected product."
        )

    return explanations
