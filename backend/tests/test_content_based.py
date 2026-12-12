"""
Unit tests for the Content-Based Recommendation Engine.

Verify product similarity, user profile construction,
personalized scoring and recommendation ranking.
"""

import numpy as np
import pandas as pd
import pytest

from backend.app.recommenders.content_based import (
    load_feature_matrices,
    recommend_similar_products,
    build_user_profile,
    calculate_personalized_scores,
    recommend_cb,
)

# ============================================================
# 1. Test Fixtures
# ============================================================


@pytest.fixture
def sample_products():
    return pd.DataFrame(
        {
            "product_id": [1, 2, 3, 4, 5, 6],
            "product_name": [
                "Office Laptop",
                "Gaming Laptop",
                "High Performance Laptop",
                "Budget Laptop",
                "Office Desktop",
                "Gaming Desktop",
            ],
            "device_type": [
                "Laptop",
                "Laptop",
                "Laptop",
                "Laptop",
                "Desktop",
                "Desktop",
            ],
        }
    )


@pytest.fixture
def sample_feature_matrices():

    laptop_matrix = pd.DataFrame(
        {
            "cpu_benchmark_score": [0.4, 0.8, 0.9, 0.2],
            "gpu_benchmark_score": [0.1, 0.9, 0.8, 0.1],
            "ram_gb": [0.5, 0.8, 0.9, 0.2],
        },
        index=pd.Index(
            [1, 2, 3, 4],
            name="product_id",
        ),
    )

    desktop_matrix = pd.DataFrame(
        {
            "cpu_benchmark_score": [0.4, 0.9],
            "gpu_benchmark_score": [0.1, 0.9],
            "ram_gb": [0.5, 0.8],
        },
        index=pd.Index(
            [5, 6],
            name="product_id",
        ),
    )

    return {
        "Laptop": laptop_matrix,
        "Desktop": desktop_matrix,
    }


# ============================================================
# 2. Feature Matrix Loading Tests
# ============================================================


def test_load_feature_matrices(
    tmp_path,
    sample_feature_matrices,
):
    sample_feature_matrices["Laptop"].to_csv(tmp_path / "laptop_feature_matrix.csv")

    sample_feature_matrices["Desktop"].to_csv(tmp_path / "desktop_feature_matrix.csv")

    matrices = load_feature_matrices(tmp_path)

    assert set(matrices.keys()) == {"Laptop", "Desktop"}

    for device_type in matrices:
        pd.testing.assert_frame_equal(
            matrices[device_type],
            sample_feature_matrices[device_type],
        )


def test_load_feature_matrices_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):
        load_feature_matrices(tmp_path)


def test_load_feature_matrices_duplicate_ids(
    tmp_path,
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"].copy()

    matrix.index = pd.Index(
        [1, 1, 3, 4],
        name="product_id",
    )

    matrix.to_csv(tmp_path / "laptop_feature_matrix.csv")

    with pytest.raises(ValueError, match="Duplicate product IDs"):
        load_feature_matrices(tmp_path)


def test_load_feature_matrices_invalid_values(
    tmp_path,
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"].copy()

    matrix.loc[1, "ram_gb"] = np.inf

    matrix.to_csv(tmp_path / "laptop_feature_matrix.csv")

    with pytest.raises(ValueError, match="Invalid feature values"):
        load_feature_matrices(tmp_path)


def test_load_feature_matrices_empty_matrix(
    tmp_path,
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"].iloc[:0]

    matrix.to_csv(tmp_path / "laptop_feature_matrix.csv")

    with pytest.raises(ValueError, match="Empty feature matrix"):
        load_feature_matrices(tmp_path)


# ============================================================
# 3. Product Similarity Tests
# ============================================================


def test_product_similarity_most_similar_first(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=3,
    )

    assert recommendations.iloc[0]["product_id"] == 3


def test_product_similarity_excludes_reference(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=3,
    )

    assert 2 not in recommendations["product_id"].values


def test_product_similarity_same_device_type(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=3,
    )

    assert recommendations["device_type"].eq("Laptop").all()


def test_product_similarity_desktop(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=5,
        top_n=3,
    )

    assert len(recommendations) == 1
    assert recommendations.iloc[0]["product_id"] == 6
    assert recommendations["device_type"].eq("Desktop").all()


def test_product_similarity_score_bounds(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=3,
    )

    assert recommendations["cb_score"].between(0, 1 + 1e-12).all()


def test_product_similarity_descending_ranking(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=3,
    )

    assert recommendations["cb_score"].is_monotonic_decreasing


def test_product_similarity_respects_top_n(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_similar_products(
        sample_products,
        sample_feature_matrices,
        product_id=2,
        top_n=1,
    )

    assert len(recommendations) == 1


def test_product_similarity_unknown_product(
    sample_products,
    sample_feature_matrices,
):
    with pytest.raises(ValueError, match="Product ID not found"):
        recommend_similar_products(
            sample_products,
            sample_feature_matrices,
            product_id=999,
        )


# ============================================================
# 4. User Profile Construction Tests
# ============================================================


def test_user_profile_single_product(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    profile = build_user_profile(matrix, [2])

    assert profile is not None

    np.testing.assert_allclose(
        profile.to_numpy(),
        matrix.loc[2].to_numpy(),
    )


def test_user_profile_multiple_products(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    profile = build_user_profile(matrix, [2, 3])

    assert profile is not None

    expected = [0.85, 0.85, 0.85]

    np.testing.assert_allclose(
        profile.to_numpy(),
        expected,
    )


def test_user_profile_ignores_duplicates(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    original = build_user_profile(matrix, [2, 3])

    duplicated = build_user_profile(matrix, [2, 2, 3])

    pd.testing.assert_series_equal(
        original,
        duplicated,
    )


def test_user_profile_ignores_unknown_ids(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    original = build_user_profile(matrix, [2, 3])

    with_unknown = build_user_profile(matrix, [2, 3, 999])

    pd.testing.assert_series_equal(
        original,
        with_unknown,
    )


def test_user_profile_ignores_other_device_type(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    original = build_user_profile(matrix, [2, 3])

    mixed = build_user_profile(matrix, [2, 3, 5, 6])

    pd.testing.assert_series_equal(
        original,
        mixed,
    )


def test_user_profile_empty_interactions(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    profile = build_user_profile(matrix, [])

    assert profile is None


def test_user_profile_no_valid_ids(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    profile = build_user_profile(matrix, [5, 6, 999])

    assert profile is None


# ============================================================
# 5. Personalized Scoring Tests
# ============================================================


def test_personalized_scores_likes_only(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[],
    )

    np.testing.assert_allclose(
        scores["cb_score"],
        scores["positive_similarity"],
    )

    assert scores["negative_similarity"].isna().all()


def test_personalized_scores_liked_product_similarity(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[],
    )

    assert scores.loc[2, "cb_score"] == pytest.approx(1.0)


def test_personalized_scores_negative_feedback_formula(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[1],
        dislike_weight=0.3,
    )

    # Product 2 has a positive similarity of 1.
    # Calculate its similarity to disliked product 1.
    negative_similarity = 0.81 / (np.sqrt(2.09) * np.sqrt(0.42))

    expected = (1.0 + 0.3 * (1 - negative_similarity)) / 1.3

    assert scores.loc[2, "cb_score"] == pytest.approx(expected)


def test_personalized_scores_negative_feedback_changes_scores(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    positive_only = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[],
    )

    combined = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[1],
    )

    assert not np.allclose(
        positive_only["cb_score"],
        combined["cb_score"],
    )


def test_personalized_scores_zero_dislike_weight(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[1],
        dislike_weight=0.0,
    )

    np.testing.assert_allclose(
        scores["cb_score"],
        scores["positive_similarity"],
    )


def test_personalized_scores_no_interactions(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[],
        disliked_ids=[],
    )

    assert scores.isna().all().all()


def test_personalized_scores_dislikes_only(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[],
        disliked_ids=[1],
    )

    assert scores["cb_score"].isna().all()


def test_personalized_scores_other_device_likes(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[5, 6],
        disliked_ids=[],
    )

    assert scores["cb_score"].isna().all()


def test_personalized_scores_bounds(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2, 3],
        disliked_ids=[1],
    )

    assert scores["cb_score"].between(0, 1).all()


def test_personalized_scores_output_structure(
    sample_feature_matrices,
):
    matrix = sample_feature_matrices["Laptop"]

    scores = calculate_personalized_scores(
        matrix,
        liked_ids=[2],
        disliked_ids=[1],
    )

    assert list(scores.columns) == [
        "positive_similarity",
        "negative_similarity",
        "cb_score",
    ]

    pd.testing.assert_index_equal(
        scores.index,
        matrix.index,
    )


# ============================================================
# 6. Recommendation Pipeline Tests
# ============================================================


def test_recommend_cb_returns_recommendations(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2],
        top_n=2,
    )

    assert len(recommendations) == 2
    assert recommendations.iloc[0]["product_id"] == 3


def test_recommend_cb_excludes_interacted_products(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2],
        disliked_ids=[1],
    )

    assert set(recommendations["product_id"]) == {3, 4}


def test_recommend_cb_same_device_type(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2, 6],
    )

    assert not recommendations.empty
    assert recommendations["device_type"].eq("Laptop").all()


def test_recommend_cb_desktop(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Desktop",
        liked_ids=[6],
    )

    assert len(recommendations) == 1
    assert recommendations.iloc[0]["product_id"] == 5


def test_recommend_cb_descending_ranking(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2],
        disliked_ids=[1],
    )

    assert not recommendations.empty
    assert recommendations["cb_score"].is_monotonic_decreasing


def test_recommend_cb_no_interactions(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
    )

    assert recommendations.empty


def test_recommend_cb_dislikes_only(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        disliked_ids=[1],
    )

    assert recommendations.empty


def test_recommend_cb_no_remaining_candidates(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2, 3],
        disliked_ids=[1, 4],
    )

    assert recommendations.empty


def test_recommend_cb_invalid_device_type(
    sample_products,
    sample_feature_matrices,
):
    with pytest.raises(ValueError, match="Invalid device type"):
        recommend_cb(
            sample_products,
            sample_feature_matrices,
            device_type="Tablet",
            liked_ids=[2],
        )


def test_recommend_cb_output_columns(
    sample_products,
    sample_feature_matrices,
):
    recommendations = recommend_cb(
        sample_products,
        sample_feature_matrices,
        device_type="Laptop",
        liked_ids=[2],
        disliked_ids=[1],
    )

    expected_columns = set(sample_products.columns) | {
        "positive_similarity",
        "negative_similarity",
        "cb_score",
    }

    assert set(recommendations.columns) == expected_columns
