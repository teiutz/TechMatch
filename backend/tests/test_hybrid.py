import numpy as np
import pandas as pd
import pytest

from backend.app.recommenders.hybrid import (
    add_cb_scores,
    calculate_hybrid_scores,
    recommend_hybrid,
)

# ============================================================
# 1. Test Fixtures
# ============================================================


@pytest.fixture
def sample_candidates():
    return pd.DataFrame(
        {
            "product_id": [1, 2, 3, 4],
            "device_type": [
                "Laptop",
                "Laptop",
                "Desktop",
                "Desktop",
            ],
            "price_ron": [3000, 5000, 3500, 4500],
            "kb_score": [0.85, 0.90, 0.88, 0.75],
        }
    )


@pytest.fixture
def sample_feature_matrices():
    return {
        "Laptop": pd.DataFrame(
            {
                "cpu_benchmark_score": [0.4, 0.8],
                "gpu_benchmark_score": [0.1, 0.9],
                "ram_gb": [0.5, 0.8],
            },
            index=pd.Index([1, 2], name="product_id"),
        ),
        "Desktop": pd.DataFrame(
            {
                "cpu_benchmark_score": [0.4, 0.9],
                "gpu_benchmark_score": [0.1, 0.9],
                "ram_gb": [0.5, 0.8],
            },
            index=pd.Index([3, 4], name="product_id"),
        ),
    }


@pytest.fixture
def sample_scored_candidates(sample_candidates):
    candidates = sample_candidates.copy()

    candidates["cb_score"] = [
        0.95,
        0.70,
        np.nan,
        np.nan,
    ]

    return candidates


@pytest.fixture
def sample_products():
    return pd.DataFrame(
        {
            "product_id": [1, 2, 3, 4],
            "product_name": [
                "Office Laptop",
                "Gaming Laptop",
                "Office Desktop",
                "Gaming Desktop",
            ],
            "device_type": ["Laptop", "Laptop", "Desktop", "Desktop"],
            "price_ron": [3000, 5000, 3500, 4500],
            "brand": ["lenovo", "asus", "hp", "acer"],
            "os_type": ["Windows", "Windows", "Linux", "Windows"],
            "gpu_type": [
                "integrated",
                "dedicated",
                "integrated",
                "dedicated",
            ],
            "ram_gb": [8, 16, 8, 32],
            "storage_gb": [512, 1000, 512, 1000],
            "gpu_vram_gb": [np.nan, 8, np.nan, 12],
            "cpu_benchmark_score": [10000, 25000, 10000, 35000],
            "gpu_benchmark_score": [1000, 18000, 1000, 25000],
            "weight_kg": [1.4, 2.5, np.nan, np.nan],
            "display_size_inch": [14.0, 16.0, np.nan, np.nan],
            "display_megapixels": [2.0736, 3.6864, np.nan, np.nan],
        }
    )


@pytest.fixture
def sample_kb_preferences():
    return {
        "workloads": {
            "Gaming": "Moderate",
        },
        "budget": 6000,
        "priorities": ["High performance"],
    }


# ============================================================
# 2. Content-Based Candidate Scoring Tests
# ============================================================


def test_add_cb_scores_preserves_candidates(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[1],
        disliked_ids=[],
    )

    assert len(result) == len(sample_candidates)

    assert result["product_id"].tolist() == (sample_candidates["product_id"].tolist())


def test_add_cb_scores_assigns_laptop_scores(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[1],
        disliked_ids=[],
    )

    laptop_scores = result.loc[
        result["device_type"] == "Laptop",
        "cb_score",
    ]

    assert laptop_scores.notna().all()


def test_add_cb_scores_assigns_desktop_scores(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[3],
        disliked_ids=[],
    )

    desktop_scores = result.loc[
        result["device_type"] == "Desktop",
        "cb_score",
    ]

    assert desktop_scores.notna().all()


def test_add_cb_scores_without_relevant_device_likes(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[1],
        disliked_ids=[],
    )

    desktop_scores = result.loc[
        result["device_type"] == "Desktop",
        "cb_score",
    ]

    assert desktop_scores.isna().all()


def test_add_cb_scores_with_mixed_device_likes(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[1, 3],
        disliked_ids=[],
    )

    assert result["cb_score"].notna().all()


def test_add_cb_scores_without_interactions(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[],
        disliked_ids=[],
    )

    assert result["cb_score"].isna().all()


def test_add_cb_scores_with_dislikes_only(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[],
        disliked_ids=[2],
    )

    assert result["cb_score"].isna().all()


def test_add_cb_scores_maps_correct_product_ids(
    sample_candidates,
    sample_feature_matrices,
):
    candidates = sample_candidates.iloc[::-1].copy()

    result = add_cb_scores(
        candidates,
        sample_feature_matrices,
        liked_ids=[1, 3],
        disliked_ids=[],
    )

    scores = result.set_index("product_id")["cb_score"]

    assert np.isclose(scores.loc[1], 1.0)
    assert np.isclose(scores.loc[3], 1.0)


def test_add_cb_scores_handles_empty_candidates(
    sample_candidates,
    sample_feature_matrices,
):
    result = add_cb_scores(
        sample_candidates.iloc[0:0],
        sample_feature_matrices,
        liked_ids=[1],
        disliked_ids=[],
    )

    assert result.empty
    assert "cb_score" in result.columns


def test_add_cb_scores_does_not_modify_input(
    sample_candidates,
    sample_feature_matrices,
):
    original = sample_candidates.copy(deep=True)

    add_cb_scores(
        sample_candidates,
        sample_feature_matrices,
        liked_ids=[1],
        disliked_ids=[],
    )

    pd.testing.assert_frame_equal(
        sample_candidates,
        original,
    )


# ============================================================
# 3. Hybrid Score Calculation Tests
# ============================================================


def test_calculate_hybrid_scores_default_weights(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(sample_scored_candidates)

    expected = [0.91, 0.78, 0.88, 0.75]

    assert np.allclose(
        result["hybrid_score"],
        expected,
    )


def test_calculate_hybrid_scores_custom_weights(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(
        sample_scored_candidates,
        kb_weight=0.5,
        cb_weight=0.5,
    )

    expected = [0.90, 0.80, 0.88, 0.75]

    assert np.allclose(
        result["hybrid_score"],
        expected,
    )


def test_calculate_hybrid_scores_kb_fallback(
    sample_scored_candidates,
):
    candidates = sample_scored_candidates.copy()
    candidates["cb_score"] = np.nan

    result = calculate_hybrid_scores(candidates)

    assert np.allclose(
        result["hybrid_score"],
        result["kb_score"],
    )


def test_calculate_hybrid_scores_kb_only_weight(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(
        sample_scored_candidates,
        kb_weight=1.0,
        cb_weight=0.0,
    )

    assert np.allclose(
        result["hybrid_score"],
        result["kb_score"],
    )


def test_calculate_hybrid_scores_cb_only_weight(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(
        sample_scored_candidates,
        kb_weight=0.0,
        cb_weight=1.0,
    )

    expected = [0.95, 0.70, 0.88, 0.75]

    assert np.allclose(
        result["hybrid_score"],
        expected,
    )


def test_calculate_hybrid_scores_within_bounds(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(sample_scored_candidates)

    assert result["hybrid_score"].between(0, 1).all()


def test_calculate_hybrid_scores_preserves_candidates(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(sample_scored_candidates)

    assert result["product_id"].tolist() == (
        sample_scored_candidates["product_id"].tolist()
    )


def test_calculate_hybrid_scores_does_not_modify_input(
    sample_scored_candidates,
):
    original = sample_scored_candidates.copy(deep=True)

    calculate_hybrid_scores(sample_scored_candidates)

    pd.testing.assert_frame_equal(
        sample_scored_candidates,
        original,
    )


def test_calculate_hybrid_scores_handles_empty_candidates(
    sample_scored_candidates,
):
    result = calculate_hybrid_scores(sample_scored_candidates.iloc[0:0])

    assert result.empty
    assert "hybrid_score" in result.columns


@pytest.mark.parametrize(
    "kb_weight, cb_weight",
    [
        (0.4, 0.4),
        (0.6, 0.6),
        (-0.2, 1.2),
        (1.2, -0.2),
        (np.nan, 0.6),
        (0.4, np.inf),
    ],
)
def test_calculate_hybrid_scores_rejects_invalid_weights(
    sample_scored_candidates,
    kb_weight,
    cb_weight,
):
    with pytest.raises(ValueError):
        calculate_hybrid_scores(
            sample_scored_candidates,
            kb_weight=kb_weight,
            cb_weight=cb_weight,
        )


# ============================================================
# 4. Hybrid Recommendation Pipeline Tests
# ============================================================


def test_recommend_hybrid_cold_start(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
    )

    assert len(result) == 4
    assert result["cb_score"].isna().all()

    assert np.allclose(
        result["hybrid_score"],
        result["kb_score"],
    )


def test_recommend_hybrid_combines_scores(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        liked_ids=[1, 3],
    )

    assert len(result) == 2
    assert result["cb_score"].notna().all()

    expected = 0.4 * result["kb_score"] + 0.6 * result["cb_score"]

    assert np.allclose(
        result["hybrid_score"],
        expected,
    )


def test_recommend_hybrid_excludes_interacted_products(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        liked_ids=[1],
        disliked_ids=[3],
    )

    assert set(result["product_id"]) == {2, 4}


def test_recommend_hybrid_respects_budget(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    preferences = {
        **sample_kb_preferences,
        "budget": 4000,
    }

    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        preferences,
        liked_ids=[2, 4],
    )

    assert set(result["product_id"]) == {1, 3}
    assert result["price_ron"].le(4000).all()


def test_recommend_hybrid_respects_device_type(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    preferences = {
        **sample_kb_preferences,
        "device_type": "Laptop",
    }

    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        preferences,
        liked_ids=[3],
    )

    assert len(result) == 2
    assert result["device_type"].eq("Laptop").all()


def test_recommend_hybrid_respects_categorical_requirements(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    preferences = {
        **sample_kb_preferences,
        "categorical_requirements": {
            "os_type": ["Windows"],
        },
    }

    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        preferences,
        liked_ids=[1],
    )

    assert set(result["product_id"]) == {2, 4}
    assert result["os_type"].eq("Windows").all()


def test_recommend_hybrid_respects_numerical_requirements(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    preferences = {
        **sample_kb_preferences,
        "numerical_requirements": {
            "ram_gb": 16,
        },
    }

    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        preferences,
        liked_ids=[1],
    )

    assert set(result["product_id"]) == {2, 4}
    assert result["ram_gb"].ge(16).all()


def test_recommend_hybrid_category_specific_fallback(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        liked_ids=[1],
    )

    laptops = result[result["device_type"] == "Laptop"]
    desktops = result[result["device_type"] == "Desktop"]

    assert len(laptops) == 1
    assert len(desktops) == 2

    assert laptops["cb_score"].notna().all()
    assert desktops["cb_score"].isna().all()

    assert np.allclose(
        desktops["hybrid_score"],
        desktops["kb_score"],
    )


def test_recommend_hybrid_dislikes_only(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        disliked_ids=[1],
    )

    assert set(result["product_id"]) == {2, 3, 4}
    assert result["cb_score"].isna().all()

    assert np.allclose(
        result["hybrid_score"],
        result["kb_score"],
    )


def test_recommend_hybrid_returns_ranked_scores(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        liked_ids=[1],
    )

    assert result["hybrid_score"].is_monotonic_decreasing
    assert result["hybrid_score"].between(0, 1).all()


def test_recommend_hybrid_respects_top_n(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        top_n=2,
    )

    assert len(result) == 2


def test_recommend_hybrid_no_eligible_candidates(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    preferences = {
        **sample_kb_preferences,
        "budget": 100,
    }

    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        preferences,
    )

    assert result.empty

    assert {
        "kb_score",
        "cb_score",
        "hybrid_score",
    }.issubset(result.columns)


def test_recommend_hybrid_all_products_interacted(
    sample_products,
    sample_feature_matrices,
    sample_kb_preferences,
):
    result = recommend_hybrid(
        sample_products,
        sample_feature_matrices,
        sample_kb_preferences,
        liked_ids=[1, 2],
        disliked_ids=[3, 4],
    )

    assert result.empty
