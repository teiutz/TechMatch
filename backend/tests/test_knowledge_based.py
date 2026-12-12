"""
Unit tests for the Knowledge-Based Recommendation Engine.

Tests workload processing, mandatory product filtering,
component scoring and recommendation behavior.
"""

from typing import cast

import numpy as np
import pandas as pd
import pytest
from backend.app.recommenders.knowledge_based import (
    KB_WEIGHTS,
    adjust_hardware_weights,
    adjust_kb_weights,
    calculate_advanced_scores,
    calculate_categorical_scores,
    calculate_hardware_scores,
    calculate_kb_score,
    calculate_laptop_scores,
    calculate_price_scores,
    combine_vram_targets,
    combine_workloads,
    filter_categorical_requirements,
    filter_numerical_requirements,
    filter_products,
    infer_vram_target,
    recommend_kb,
    update_hardware_targets,
)

# ============================================================
# 1. Test Fixtures
# ============================================================


@pytest.fixture
def sample_products():

    return pd.DataFrame(
        {
            "product_id": [1, 2, 3, 4],
            "device_type": ["Laptop", "Laptop", "Desktop", "Laptop"],
            "price_ron": [3000, 5500, 4500, 7000],
            "brand": ["lenovo", "asus", "hp", "apple"],
            "os_type": ["Windows", "Windows", "Windows", "macOS"],
            "gpu_type": ["integrated", "dedicated", "dedicated", "integrated"],
            "ram_gb": [8, 16, 32, 16],
            "storage_gb": [512, 1000, 1000, 512],
            "gpu_vram_gb": [np.nan, 8, 12, np.nan],
            "cpu_benchmark_score": [10000, 18000, 35000, 25000],
            "gpu_benchmark_score": [1000, 10000, 25000, 5000],
            "weight_kg": [1.3, 2.6, np.nan, 1.5],
            "display_size_inch": [14.0, 16.0, np.nan, 13.0],
            "display_megapixels": [2.0736, 3.6864, np.nan, 8.2944],
        }
    )


# ============================================================
# 2. Workload Processing Tests
# ============================================================


def test_combine_workloads():

    workloads = {
        "Gaming": "Intensive",
        "Programming": "Moderate",
        "Office and study": "Basic",
    }

    targets, weights = combine_workloads(workloads)

    assert targets == {
        "cpu": 25000,
        "gpu": 18000,
        "ram": 32,
        "storage": 1000,
    }

    assert np.isclose(sum(weights.values()), 1.0)


def test_update_hardware_targets():

    targets, _ = combine_workloads({"Gaming": "Intensive"})

    updated = update_hardware_targets(targets, preferred_ram=64, preferred_storage=2000)

    assert updated["ram"] == 64
    assert updated["storage"] == 2000

    # Original targets remain unchanged.
    assert targets["ram"] == 32
    assert targets["storage"] == 1000


def test_adjust_hardware_weights():

    _, weights = combine_workloads({"Gaming": "Intensive"})

    adjusted = adjust_hardware_weights(weights, priorities=["High performance"])

    assert adjusted["cpu"] > weights["cpu"]
    assert adjusted["gpu"] > weights["gpu"]

    assert np.isclose(sum(adjusted.values()), 1.0)


def test_vram_target_most_demanding_workload():

    workloads = {
        "Office and study": "Basic",
        "Gaming": "Moderate",
        "AI and ML": "Intensive",
    }

    assert infer_vram_target(workloads) == 16


def test_vram_target_without_demanding_workloads():

    workloads = {
        "Office and study": "Moderate",
        "Everyday use": "Basic",
    }

    assert infer_vram_target(workloads) is None


def test_vram_target_with_explicit_preference():

    workloads = {"Gaming": "Moderate"}

    assert combine_vram_targets(workloads, 4) == 6
    assert combine_vram_targets(workloads, 12) == 12
    assert combine_vram_targets(workloads) == 6

    assert combine_vram_targets({"Office and study": "Basic"}, 8) == 8


# ============================================================
# 3. Product Filtering Tests
# ============================================================


def test_filter_products(sample_products):

    result = filter_products(
        sample_products,
        device_type="Laptop",
        budget=5000,
        budget_flexibility=0.1,
    )

    assert result["product_id"].tolist() == [1, 2]


def test_filter_categorical_requirements(sample_products):

    result = filter_categorical_requirements(
        sample_products,
        requirements={"os_type": ["Windows"], "gpu_type": ["dedicated"]},
    )

    assert result["product_id"].tolist() == [2, 3]


def test_filter_numerical_requirements(sample_products):

    result = filter_numerical_requirements(
        sample_products,
        requirements={"ram_gb": 16, "gpu_vram_gb": 8},
    )

    assert result["product_id"].tolist() == [2, 3]


def test_combined_filters(sample_products):

    result = filter_products(
        sample_products,
        device_type="Laptop",
        budget=5000,
        budget_flexibility=0.1,
    )

    result = filter_categorical_requirements(
        result, requirements={"os_type": ["Windows"]}
    )

    result = filter_numerical_requirements(result, requirements={"ram_gb": 16})

    assert result["product_id"].tolist() == [2]


def test_no_requirements(sample_products):

    result = filter_products(sample_products)

    result = filter_categorical_requirements(result, {})
    result = filter_numerical_requirements(result, {})

    pd.testing.assert_frame_equal(result, sample_products)


def test_impossible_budget(sample_products):

    result = filter_products(sample_products, budget=100)

    assert result.empty


# ============================================================
# 4. Component Scoring Tests
# ============================================================

# ------------------------------------------------------------
# 4.1 Hardware Scoring
# ------------------------------------------------------------


def test_hardware_score_bounds(sample_products):

    targets, weights = combine_workloads({"Gaming": "Moderate"})

    result = calculate_hardware_scores(sample_products, targets, weights)

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[2, "hardware_score"]), 1.0)
    assert np.isclose(cast(float, scores.loc[3, "hardware_score"]), 1.0)

    assert cast(float, scores.loc[1, "hardware_score"]) < 1.0

    assert result["hardware_score"].between(0, 1).all()

    assert "hardware_score" not in sample_products.columns


def test_hardware_score_formula(sample_products):

    targets, weights = combine_workloads({"Gaming": "Moderate"})

    result = calculate_hardware_scores(sample_products, targets, weights)

    product = result.set_index("product_id").loc[1]

    expected = (
        (10000 / 18000) * 0.25
        + (1000 / 10000) * 0.45
        + (8 / 16) * 0.20
        + (512 / 1000) * 0.10
    )

    assert np.isclose(cast(float, product["hardware_score"]), expected)


# ------------------------------------------------------------
# 4.2 Price Scoring
# ------------------------------------------------------------


def test_calculate_price_scores(sample_products):

    result = calculate_price_scores(
        sample_products, budget=5000, budget_flexibility=0.1
    )

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "price_score"]), 1 - 3000 / 5500)

    assert np.isclose(cast(float, scores.loc[2, "price_score"]), 0.0)

    assert result["price_score"].between(0, 1).all()

    assert "price_score" not in sample_products.columns


def test_price_scores_without_budget(sample_products):

    result = calculate_price_scores(sample_products, budget=None)

    assert result["price_score"].isna().all()


# ------------------------------------------------------------
# 4.3 Categorical Preference Scoring
# ------------------------------------------------------------


def test_categorical_score_matches(sample_products):

    result = calculate_categorical_scores(
        sample_products,
        preferences={"brand": ["lenovo", "asus"], "os_type": ["Windows"]},
    )

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "categorical_score"]), 1.0)
    assert np.isclose(cast(float, scores.loc[3, "categorical_score"]), 0.5)
    assert np.isclose(cast(float, scores.loc[4, "categorical_score"]), 0.0)

    assert len(result) == len(sample_products)


def test_categorical_score_without_preferences(sample_products):

    result = calculate_categorical_scores(sample_products, preferences={})

    assert result["categorical_score"].isna().all()


# ------------------------------------------------------------
# 4.4 Laptop-Specific Scoring
# ------------------------------------------------------------


def test_portability_score_formula(sample_products):

    result = calculate_laptop_scores(sample_products, portability="Very important")

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "portability_score"]), 1.0)
    assert np.isclose(cast(float, scores.loc[2, "portability_score"]), 0.5)
    assert np.isclose(cast(float, scores.loc[3, "portability_score"]), 0.0)


def test_display_size_score_formula(sample_products):

    result = calculate_laptop_scores(sample_products, display_size="Standard")

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "display_size_score"]), 14 / 15)

    assert np.isclose(cast(float, scores.loc[2, "display_size_score"]), 1.0)

    assert pd.isna(scores.loc[3, "display_size_score"])


def test_laptop_scores_without_preferences(sample_products):

    result = calculate_laptop_scores(sample_products)

    assert result["portability_score"].isna().all()
    assert result["display_size_score"].isna().all()


# ------------------------------------------------------------
# 4.5 Advanced Hardware and Resolution Scoring
# ------------------------------------------------------------


def test_vram_score_formula(sample_products):

    result = calculate_advanced_scores(sample_products, preferred_vram=8)

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "vram_score"]), 0.0)

    assert np.isclose(cast(float, scores.loc[2, "vram_score"]), 1.0)

    assert np.isclose(cast(float, scores.loc[3, "vram_score"]), 1.0)

    assert result["vram_score"].between(0, 1).all()


def test_vram_score_partial_satisfaction(sample_products):

    result = calculate_advanced_scores(sample_products, preferred_vram=16)

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[2, "vram_score"]), 0.5)

    assert np.isclose(cast(float, scores.loc[3, "vram_score"]), 0.75)


def test_resolution_score_formula(sample_products):

    result = calculate_advanced_scores(sample_products, preferred_resolution="QHD")

    scores = result.set_index("product_id")

    assert np.isclose(cast(float, scores.loc[1, "resolution_score"]), 2.0736 / 3.6864)

    assert np.isclose(cast(float, scores.loc[2, "resolution_score"]), 1.0)

    assert pd.isna(scores.loc[3, "resolution_score"])

    assert np.isclose(cast(float, scores.loc[4, "resolution_score"]), 1.0)


def test_advanced_scores_without_preferences(sample_products):

    result = calculate_advanced_scores(sample_products)

    assert result["vram_score"].isna().all()
    assert result["resolution_score"].isna().all()


# ============================================================
# 5. Final Scoring Tests
# ============================================================

# ------------------------------------------------------------
# 5.1 Overall Weight Adjustments
# ------------------------------------------------------------


def test_kb_weights_without_priorities():

    adjusted = adjust_kb_weights(KB_WEIGHTS, [])

    for component, weight in KB_WEIGHTS.items():
        assert np.isclose(adjusted[component], weight)


def test_kb_weights_high_performance():

    adjusted = adjust_kb_weights(KB_WEIGHTS, ["High performance"])

    assert np.isclose(adjusted["hardware_score"], 0.675)
    assert np.isclose(adjusted["price_score"], 0.075)

    assert np.isclose(sum(adjusted.values()), 1.0)

    # Original configuration remains unchanged.
    assert KB_WEIGHTS["hardware_score"] == 0.60
    assert KB_WEIGHTS["price_score"] == 0.15


def test_kb_weights_affordable_price():

    adjusted = adjust_kb_weights(KB_WEIGHTS, ["Affordable price"])

    assert np.isclose(adjusted["hardware_score"], 0.45)
    assert np.isclose(adjusted["price_score"], 0.30)

    assert np.isclose(sum(adjusted.values()), 1.0)


def test_kb_weights_price_performance_balance():

    adjusted = adjust_kb_weights(KB_WEIGHTS, ["Price-performance balance"])

    assert np.isclose(adjusted["hardware_score"], 0.525)
    assert np.isclose(adjusted["price_score"], 0.225)

    assert np.isclose(sum(adjusted.values()), 1.0)


def test_kb_weights_combined_priorities():

    adjusted = adjust_kb_weights(
        KB_WEIGHTS,
        ["Portability", "Display size and resolution"],
    )

    assert adjusted["portability_score"] > KB_WEIGHTS["portability_score"]

    assert adjusted["display_size_score"] > KB_WEIGHTS["display_size_score"]

    assert adjusted["resolution_score"] > KB_WEIGHTS["resolution_score"]

    assert np.isclose(sum(adjusted.values()), 1.0)


# ------------------------------------------------------------
# 5.2 Final Knowledge-Based Score
# ------------------------------------------------------------


def test_kb_score_formula():

    products = pd.DataFrame(
        {
            "hardware_score": [0.90],
            "price_score": [0.40],
        }
    )

    result = calculate_kb_score(products, KB_WEIGHTS)

    expected = (0.90 * 0.60 + 0.40 * 0.15) / (0.60 + 0.15)

    assert np.isclose(cast(float, result.loc[0, "kb_score"]), expected)


def test_kb_score_excludes_inactive_components():

    products = pd.DataFrame(
        {
            "hardware_score": [0.80, 0.80],
            "price_score": [np.nan, 0.0],
        }
    )

    result = calculate_kb_score(products, KB_WEIGHTS)

    assert np.isclose(cast(float, result.loc[0, "kb_score"]), 0.80)

    assert np.isclose(cast(float, result.loc[1, "kb_score"]), 0.64)


def test_kb_score_bounds():

    products = pd.DataFrame(
        {
            "hardware_score": [0.0, 0.5, 1.0],
            "price_score": [0.0, 0.5, 1.0],
        }
    )

    result = calculate_kb_score(products, KB_WEIGHTS)

    np.testing.assert_allclose(result["kb_score"].to_numpy(), [0.0, 0.5, 1.0])

    assert result["kb_score"].between(0, 1).all()

    assert "kb_score" not in products.columns


def test_kb_score_without_active_components():

    products = pd.DataFrame(
        {
            "hardware_score": [np.nan],
            "price_score": [np.nan],
        }
    )

    result = calculate_kb_score(products, KB_WEIGHTS)

    assert result["kb_score"].isna().all()


# ============================================================
# 6. Recommendation Pipeline Tests
# ============================================================


def test_kb_recommendation_ranking(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"Gaming": "Moderate"},
        device_type="Laptop",
        budget=6000,
    )

    assert result["product_id"].tolist() == [2, 1]

    assert result["kb_score"].is_monotonic_decreasing

    assert result["kb_score"].between(0, 1).all()

    assert "kb_score" not in sample_products.columns


def test_kb_respects_mandatory_requirements(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"Gaming": "Moderate"},
        device_type="Laptop",
        budget=5000,
        budget_flexibility=0.1,
        categorical_requirements={
            "os_type": ["Windows"],
            "gpu_type": ["dedicated"],
        },
        numerical_requirements={
            "ram_gb": 16,
            "gpu_vram_gb": 8,
        },
    )

    assert result["product_id"].tolist() == [2]

    assert result["device_type"].eq("Laptop").all()

    assert result["price_ron"].le(5500).all()

    assert result["os_type"].eq("Windows").all()

    assert result["gpu_type"].eq("dedicated").all()

    assert result["ram_gb"].ge(16).all()

    assert result["gpu_vram_gb"].ge(8).all()


def test_kb_soft_preferences_preserve_candidates(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"Office and study": "Basic"},
        categorical_preferences={
            "brand": ["lenovo"],
        },
    )

    assert len(result) == len(sample_products)

    assert set(result["product_id"]) == set(sample_products["product_id"])

    assert result["categorical_score"].between(0, 1).all()


def test_kb_recommendations_without_budget(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"Office and study": "Basic"},
    )

    assert len(result) == len(sample_products)

    assert result["price_score"].isna().all()

    assert result["kb_score"].notna().all()

    assert result["kb_score"].between(0, 1).all()


def test_kb_returns_empty_when_no_products_qualify(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"Gaming": "Intensive"},
        budget=100,
    )

    assert result.empty


def test_kb_disables_vram_for_required_integrated_gpu(sample_products):

    result = recommend_kb(
        products=sample_products,
        workloads={"AI and ML": "Moderate"},
        categorical_requirements={
            "gpu_type": ["integrated"],
        },
    )

    assert not result.empty

    assert result["gpu_type"].eq("integrated").all()

    assert result["vram_score"].isna().all()

    assert result["kb_score"].notna().all()


def test_kb_requires_at_least_one_workload(sample_products):

    with pytest.raises(ValueError, match="At least one workload is required."):
        recommend_kb(
            products=sample_products,
            workloads={},
        )
