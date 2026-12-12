"""
Content-Based Recommendation Engine.

Recommends similar and personalized products using
precomputed product feature matrices.

The engine operates independently of the API and database.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity

# ============================================================
# 1. Configuration
# ============================================================

DEFAULT_DISLIKE_WEIGHT = 0.3

DEFAULT_TOP_N = 10

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = PROJECT_ROOT / "data"

MATRIX_FILENAMES = {
    "Laptop": "laptop_feature_matrix.csv",
    "Desktop": "desktop_feature_matrix.csv",
}

# ============================================================
# 2. Feature Matrix Loading
# ============================================================


def load_feature_matrices(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """
    Load precomputed Content-Based feature matrices
    for laptops and desktops.
    """

    matrices = {}

    for device_type, filename in MATRIX_FILENAMES.items():

        matrix = pd.read_csv(
            data_dir / filename,
            index_col="product_id",
        )

        if matrix.empty:
            raise ValueError(f"Empty feature matrix for {device_type}.")

        if not matrix.index.is_unique:
            raise ValueError(f"Duplicate product IDs in {device_type} matrix.")

        if not np.isfinite(matrix.to_numpy()).all():
            raise ValueError(f"Invalid feature values in {device_type} matrix.")

        matrices[device_type] = matrix

    return matrices


# ============================================================
# 3. Product Similarity
# ============================================================


def recommend_similar_products(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    product_id: int,
    top_n: int = DEFAULT_TOP_N,
) -> pd.DataFrame:
    """
    Recommend the most similar products from the same
    device category using cosine similarity.
    """

    # Identify the corresponding feature matrix.
    if product_id in feature_matrices["Laptop"].index:
        matrix = feature_matrices["Laptop"]

    elif product_id in feature_matrices["Desktop"].index:
        matrix = feature_matrices["Desktop"]

    else:
        raise ValueError("Product ID not found.")

    # Extract the reference product's feature vector.
    reference = matrix.loc[[product_id]]

    # Calculate similarity against all products in the category.
    similarities = cosine_similarity(
        reference,
        matrix,
    ).ravel()

    scores = pd.Series(
        similarities,
        index=matrix.index,
        name="cb_score",
    )

    # Exclude the reference product.
    scores = scores.drop(product_id)

    # Select the most similar products.
    top_scores = scores.nlargest(top_n)

    # Retrieve product information.
    recommendations = products.set_index("product_id").loc[top_scores.index].copy()

    recommendations["cb_score"] = top_scores

    return recommendations.reset_index()


# ============================================================
# 4. User Profile Construction
# ============================================================


def build_user_profile(
    feature_matrix: pd.DataFrame,
    product_ids: list[int],
) -> pd.Series | None:
    """
    Construct a user profile by averaging the feature
    vectors of valid interacted products.
    """

    # Remove duplicate IDs and ignore products
    # outside the current feature matrix.
    valid_ids = [
        product_id
        for product_id in dict.fromkeys(product_ids)
        if product_id in feature_matrix.index
    ]

    if not valid_ids:
        return None

    profile = feature_matrix.loc[valid_ids].mean(axis=0)

    return profile


# ============================================================
# 5. Personalized Scoring
# ============================================================


def calculate_personalized_scores(
    feature_matrix: pd.DataFrame,
    liked_ids: list[int],
    disliked_ids: list[int],
    dislike_weight: float = DEFAULT_DISLIKE_WEIGHT,
) -> pd.DataFrame:
    """
    Calculate personalized Content-Based scores using
    positive and negative user profiles.
    """

    positive_profile = build_user_profile(feature_matrix, liked_ids)

    negative_profile = build_user_profile(feature_matrix, disliked_ids)

    scores = pd.DataFrame(index=feature_matrix.index)

    # No positive feedback: CB scoring is unavailable.
    if positive_profile is None:
        scores["positive_similarity"] = np.nan
        scores["negative_similarity"] = np.nan
        scores["cb_score"] = np.nan

        return scores

    # Similarity to liked products.
    scores["positive_similarity"] = (
        cosine_similarity(
            feature_matrix,
            positive_profile.to_numpy().reshape(1, -1),
        )
        .ravel()
        .clip(0, 1)
    )

    # Incorporate negative feedback when available.
    if negative_profile is not None:

        scores["negative_similarity"] = (
            cosine_similarity(
                feature_matrix,
                negative_profile.to_numpy().reshape(1, -1),
            )
            .ravel()
            .clip(0, 1)
        )

        scores["cb_score"] = (
            scores["positive_similarity"]
            + dislike_weight * (1 - scores["negative_similarity"])
        ) / (1 + dislike_weight)

    else:
        scores["negative_similarity"] = np.nan

        scores["cb_score"] = scores["positive_similarity"]

    return scores


# ============================================================
# 6. Recommendation Pipeline
# ============================================================


def recommend_cb(
    products: pd.DataFrame,
    feature_matrices: dict[str, pd.DataFrame],
    device_type: str,
    liked_ids: list[int] | None = None,
    disliked_ids: list[int] | None = None,
    dislike_weight: float = DEFAULT_DISLIKE_WEIGHT,
    top_n: int = DEFAULT_TOP_N,
) -> pd.DataFrame:
    """
    Recommend products based on positive and negative
    user interactions within a specific device category.
    """

    liked_ids = liked_ids or []
    disliked_ids = disliked_ids or []

    # Select the appropriate feature matrix.
    if device_type not in feature_matrices:
        raise ValueError("Invalid device type.")

    feature_matrix = feature_matrices[device_type]

    # Calculate personalized scores.
    scores = calculate_personalized_scores(
        feature_matrix,
        liked_ids,
        disliked_ids,
        dislike_weight,
    )

    # Exclude previously interacted products.
    interacted_ids = set(liked_ids) | set(disliked_ids)

    scores = scores.drop(
        index=list(interacted_ids),
        errors="ignore",
    )

    # Remove products without valid CB scores.
    scores = scores.dropna(subset=["cb_score"])

    # Select the highest-scoring products.
    top_scores = scores.nlargest(top_n, "cb_score")

    # Retrieve product information and recommendation scores.
    recommendations = (
        products.set_index("product_id").loc[top_scores.index].join(top_scores)
    )

    return recommendations.reset_index()
