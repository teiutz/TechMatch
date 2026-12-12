"""
Knowledge-Based Recommendation Engine.

Recommends laptops and desktops based on explicit user
requirements, workloads, budget and preferences.

The engine operates independently of the API and database.
"""

import numpy as np
import pandas as pd

# ============================================================
# 1. Configuration
# ============================================================

HARDWARE_FEATURES = ["cpu", "gpu", "ram", "storage"]

INTENSITY_FACTORS = {"Basic": 1, "Moderate": 2, "Intensive": 3}

INTENSITY_INDICES = {"Basic": 0, "Moderate": 1, "Intensive": 2}

# Hardware targets ordered as:
# (CPU benchmark, GPU benchmark, RAM GB, storage GB)
#
# Each workload contains three intensity levels:
# Basic, Moderate, Intensive.

HARDWARE_TARGETS = {
    "Office and study": [
        (5000, 1000, 8, 256),
        (10000, 1000, 16, 512),
        (18000, 2500, 16, 512),
    ],
    "Everyday use": [
        (5000, 1000, 8, 256),
        (10000, 1000, 16, 512),
        (18000, 1000, 16, 512),
    ],
    "Gaming": [
        (10000, 5000, 8, 512),
        (18000, 10000, 16, 1000),
        (25000, 18000, 32, 1000),
    ],
    "Photo editing": [
        (10000, 2500, 16, 512),
        (18000, 5000, 16, 1000),
        (25000, 10000, 32, 1000),
    ],
    "Video editing and 3D": [
        (18000, 5000, 16, 512),
        (25000, 10000, 32, 1000),
        (35000, 18000, 32, 2000),
    ],
    "Programming": [
        (10000, 1000, 8, 256),
        (18000, 2500, 16, 512),
        (35000, 2500, 32, 1000),
    ],
    "AI and ML": [
        (10000, 1000, 16, 512),
        (25000, 10000, 32, 1000),
        (35000, 25000, 64, 2000),
    ],
}

# Relative importance of hardware components per workload.

HARDWARE_WEIGHTS = {
    "Office and study": {"cpu": 0.35, "gpu": 0.05, "ram": 0.40, "storage": 0.20},
    "Everyday use": {"cpu": 0.40, "gpu": 0.10, "ram": 0.30, "storage": 0.20},
    "Gaming": {"cpu": 0.25, "gpu": 0.45, "ram": 0.20, "storage": 0.10},
    "Photo editing": {"cpu": 0.30, "gpu": 0.25, "ram": 0.30, "storage": 0.15},
    "Video editing and 3D": {"cpu": 0.30, "gpu": 0.35, "ram": 0.25, "storage": 0.10},
    "Programming": {"cpu": 0.45, "gpu": 0.05, "ram": 0.35, "storage": 0.15},
    "AI and ML": {"cpu": 0.25, "gpu": 0.40, "ram": 0.25, "storage": 0.10},
}

HARDWARE_PRIORITIES = {
    "High performance": ["cpu", "gpu"],
    "RAM and storage": ["ram", "storage"],
}

FEATURE_COLUMNS = {
    "cpu": "cpu_benchmark_score",
    "gpu": "gpu_benchmark_score",
    "ram": "ram_gb",
    "storage": "storage_gb",
}
PORTABILITY_TARGETS = {
    "Very important": 1.3,
    "Important": 1.7,
    "Moderately important": 2.2,
}

DISPLAY_SIZE_RANGES = {"Compact": (None, 15), "Standard": (15, 16), "Large": (16, None)}

VRAM_TARGETS = {
    "Gaming": {"Moderate": 6, "Intensive": 8},
    "Video editing and 3D": {"Moderate": 8, "Intensive": 12},
    "AI and ML": {"Moderate": 8, "Intensive": 16},
}

RESOLUTION_TARGETS = {"FHD": 2.0736, "QHD": 3.6864, "4K": 8.2944}

KB_WEIGHTS = {
    "hardware_score": 0.60,
    "price_score": 0.15,
    "categorical_score": 0.10,
    "portability_score": 0.05,
    "display_size_score": 0.03,
    "vram_score": 0.05,
    "resolution_score": 0.02,
}
# ============================================================
# 2. Workload Processing
# ============================================================


def combine_workloads(
    selected_workloads: dict[str, str],
) -> tuple[dict[str, int], dict[str, float]]:
    """
    Combine selected workloads into hardware targets and weights.

    Hardware targets use the maximum requirement across workloads.
    Hardware weights are averaged according to workload intensity.
    """

    if not selected_workloads:
        raise ValueError("At least one workload is required.")

    combined_targets = {feature: 0 for feature in HARDWARE_FEATURES}

    combined_weights = {feature: 0.0 for feature in HARDWARE_FEATURES}

    total_factor = 0

    for usage, intensity in selected_workloads.items():

        targets = HARDWARE_TARGETS[usage][INTENSITY_INDICES[intensity]]

        weights = HARDWARE_WEIGHTS[usage]
        factor = INTENSITY_FACTORS[intensity]

        for feature, target in zip(HARDWARE_FEATURES, targets):
            combined_targets[feature] = max(combined_targets[feature], target)

            combined_weights[feature] += weights[feature] * factor

        total_factor += factor

    combined_weights = {
        feature: weight / total_factor for feature, weight in combined_weights.items()
    }

    return combined_targets, combined_weights


def update_hardware_targets(
    targets: dict[str, int],
    preferred_ram: int | None = None,
    preferred_storage: int | None = None,
) -> dict[str, int]:
    """
    Increase inferred RAM and storage targets when the
    user explicitly prefers higher specifications.
    """

    updated = targets.copy()

    if preferred_ram is not None:
        updated["ram"] = max(updated["ram"], preferred_ram)

    if preferred_storage is not None:
        updated["storage"] = max(updated["storage"], preferred_storage)

    return updated


def adjust_hardware_weights(
    weights: dict[str, float], priorities: list[str]
) -> dict[str, float]:
    """
    Increase the importance of hardware components
    associated with the selected user priorities.
    """

    adjusted = weights.copy()

    for priority in priorities:

        for feature in HARDWARE_PRIORITIES.get(priority, []):
            adjusted[feature] *= 1.5

    total = sum(adjusted.values())

    return {feature: weight / total for feature, weight in adjusted.items()}


def infer_vram_target(workloads: dict[str, str]) -> int | None:
    """
    Infer the highest dedicated VRAM requirement
    across the selected workloads.
    """

    targets = []

    for workload, intensity in workloads.items():

        target = VRAM_TARGETS.get(workload, {}).get(intensity)

        if target is not None:
            targets.append(target)

    return max(targets) if targets else None


def combine_vram_targets(
    workloads: dict[str, str], preferred_vram: int | None = None
) -> int | None:
    """
    Combine inferred and explicitly preferred VRAM targets.
    """

    inferred_vram = infer_vram_target(workloads)

    targets = [
        target for target in [inferred_vram, preferred_vram] if target is not None
    ]

    return max(targets) if targets else None


# ============================================================
# 3. Product Filtering
# ============================================================


def filter_products(
    products: pd.DataFrame,
    device_type: str | None = None,
    budget: float | None = None,
    budget_flexibility: float = 0,
) -> pd.DataFrame:
    """
    Filter products by device type and maximum allowed budget.
    """

    filtered = products.copy()

    if device_type is not None:
        filtered = filtered[filtered["device_type"] == device_type]

    if budget is not None:
        max_budget = budget * (1 + budget_flexibility)

        filtered = filtered[filtered["price_ron"] <= max_budget]

    return filtered


def filter_categorical_requirements(
    products: pd.DataFrame, requirements: dict[str, list[str]]
) -> pd.DataFrame:
    """
    Keep products that satisfy all mandatory
    categorical requirements.
    """

    filtered = products.copy()

    for column, required_values in requirements.items():

        if not required_values:
            continue

        filtered = filtered[filtered[column].isin(required_values)]

    return filtered


def filter_numerical_requirements(
    products: pd.DataFrame, requirements: dict[str, int | float | None]
) -> pd.DataFrame:
    """
    Keep products that satisfy all mandatory
    minimum numerical requirements.
    """

    filtered = products.copy()

    for column, minimum in requirements.items():

        if minimum is not None:
            filtered = filtered[filtered[column] >= minimum]

    return filtered


# ============================================================
# 4. Component Scoring
# ============================================================


def calculate_hardware_scores(
    products: pd.DataFrame, targets: dict[str, int], weights: dict[str, float]
) -> pd.DataFrame:
    """
    Calculate hardware satisfaction and the weighted
    hardware score for each product.
    """

    scored = products.copy()
    scored["hardware_score"] = 0.0

    for feature, column in FEATURE_COLUMNS.items():

        satisfaction = (scored[column] / targets[feature]).clip(0, 1)

        scored[f"{feature}_satisfaction"] = satisfaction

        scored["hardware_score"] += satisfaction * weights[feature]

    return scored


def calculate_price_scores(
    products: pd.DataFrame, budget: float | None, budget_flexibility: float = 0
) -> pd.DataFrame:
    """
    -> Reward lower prices relative to the maximum allowed budget.
    -> Price scoring is inactive when no budget is specified.
    """

    scored = products.copy()

    if budget is None:
        scored["price_score"] = np.nan
        return scored

    max_budget = budget * (1 + budget_flexibility)

    scored["price_score"] = (1 - scored["price_ron"] / max_budget).clip(0, 1)

    return scored


def calculate_categorical_scores(
    products: pd.DataFrame, preferences: dict[str, list[str]]
) -> pd.DataFrame:
    """
    Calculate satisfaction of optional categorical preferences.
    """

    scored = products.copy()
    score_columns = []

    for column, preferred_values in preferences.items():

        if not preferred_values:
            continue

        score_column = f"{column}_score"

        scored[score_column] = (scored[column].isin(preferred_values)).astype(float)

        score_columns.append(score_column)

    if score_columns:
        scored["categorical_score"] = scored[score_columns].mean(axis=1)
    else:
        scored["categorical_score"] = np.nan

    return scored


def calculate_laptop_scores(
    products: pd.DataFrame,
    portability: str | None = None,
    display_size: str | None = None,
) -> pd.DataFrame:
    """
    Calculate portability and display size satisfaction.
    """

    scored = products.copy()

    laptop_mask = scored["device_type"] == "Laptop"

    scored["portability_score"] = np.nan
    scored["display_size_score"] = np.nan

    if portability in PORTABILITY_TARGETS:

        target = PORTABILITY_TARGETS[portability]

        scored.loc[laptop_mask, "portability_score"] = (
            target / scored.loc[laptop_mask, "weight_kg"]
        ).clip(0, 1)

        scored.loc[~laptop_mask, "portability_score"] = 0.0

    if display_size in DISPLAY_SIZE_RANGES:

        lower, upper = DISPLAY_SIZE_RANGES[display_size]

        size = scored.loc[laptop_mask, "display_size_inch"]

        satisfaction = pd.Series(1.0, index=size.index)

        if lower is not None:
            satisfaction = np.minimum(satisfaction, size / lower)

        if upper is not None:
            satisfaction = np.minimum(satisfaction, upper / size)

        scored.loc[laptop_mask, "display_size_score"] = satisfaction.clip(0, 1)

    return scored


def calculate_advanced_scores(
    products: pd.DataFrame,
    preferred_vram: int | None = None,
    preferred_resolution: str | None = None,
) -> pd.DataFrame:
    """
    Calculate dedicated VRAM and display resolution satisfaction.
    """

    scored = products.copy()

    scored["vram_score"] = np.nan
    scored["resolution_score"] = np.nan

    if preferred_vram is not None:

        scored["vram_score"] = (scored["gpu_vram_gb"].fillna(0) / preferred_vram).clip(
            0, 1
        )

    if preferred_resolution in RESOLUTION_TARGETS:

        target = RESOLUTION_TARGETS[preferred_resolution]

        laptop_mask = scored["device_type"] == "Laptop"

        scored.loc[laptop_mask, "resolution_score"] = (
            scored.loc[laptop_mask, "display_megapixels"] / target
        ).clip(0, 1)

    return scored


# ============================================================
# 5. Final Scoring
# ============================================================


def adjust_kb_weights(
    weights: dict[str, float], priorities: list[str]
) -> dict[str, float]:
    """
    Adjust overall scoring weights according to user priorities.
    """

    adjusted = weights.copy()

    if "High performance" in priorities:
        adjusted["hardware_score"] = 0.675
        adjusted["price_score"] = 0.075

    elif "Affordable price" in priorities:
        adjusted["hardware_score"] = 0.45
        adjusted["price_score"] = 0.30

    elif "Price-performance balance" in priorities:
        adjusted["hardware_score"] = 0.525
        adjusted["price_score"] = 0.225

    if "Portability" in priorities:
        adjusted["portability_score"] *= 1.5

    if "Display size and resolution" in priorities:
        adjusted["display_size_score"] *= 1.5
        adjusted["resolution_score"] *= 1.5

    total = sum(adjusted.values())

    return {component: weight / total for component, weight in adjusted.items()}


def calculate_kb_score(
    products: pd.DataFrame, weights: dict[str, float]
) -> pd.DataFrame:
    """
    Calculate the weighted average of active component scores.

    Inactive components are excluded from both the weighted
    sum and the total applicable weight.
    """

    scored = products.copy()

    weighted_sum = pd.Series(0.0, index=scored.index)
    total_weight = pd.Series(0.0, index=scored.index)

    for column, weight in weights.items():

        if column not in scored.columns:
            continue

        active = scored[column].notna()

        weighted_sum += scored[column].fillna(0) * weight

        total_weight += active.astype(float) * weight

    scored["kb_score"] = weighted_sum / total_weight

    return scored


# ============================================================
# 6. Recommendation Pipeline
# ============================================================


def recommend_kb(
    products: pd.DataFrame,
    workloads: dict[str, str],
    device_type: str | None = None,
    budget: float | None = None,
    budget_flexibility: float = 0,
    priorities: list[str] | None = None,
    categorical_preferences: dict[str, list[str]] | None = None,
    categorical_requirements: dict[str, list[str]] | None = None,
    numerical_requirements: dict[str, int | float | None] | None = None,
    portability: str | None = None,
    display_size: str | None = None,
    preferred_ram: int | None = None,
    preferred_storage: int | None = None,
    preferred_vram: int | None = None,
    preferred_resolution: str | None = None,
) -> pd.DataFrame:
    """
    Rank products according to explicit user requirements
    and preferences.

    Mandatory requirements are applied before scoring.
    Returns all eligible products ranked by Knowledge-Based score.
    """

    priorities = priorities or []
    categorical_preferences = categorical_preferences or {}
    categorical_requirements = categorical_requirements or {}
    numerical_requirements = numerical_requirements or {}

    # 1. Determine hardware targets and importance weights.
    targets, weights = combine_workloads(workloads)

    targets = update_hardware_targets(targets, preferred_ram, preferred_storage)

    weights = adjust_hardware_weights(weights, priorities)

    # 2. Apply mandatory requirements.
    filtered = filter_products(products, device_type, budget, budget_flexibility)

    filtered = filter_categorical_requirements(filtered, categorical_requirements)

    filtered = filter_numerical_requirements(filtered, numerical_requirements)

    if filtered.empty:
        return filtered

    # 3. Calculate individual component scores.
    scored = calculate_hardware_scores(filtered, targets, weights)

    scored = calculate_price_scores(scored, budget, budget_flexibility)

    scored = calculate_categorical_scores(scored, categorical_preferences)

    scored = calculate_laptop_scores(scored, portability, display_size)

    # 4. Determine advanced hardware targets.
    effective_vram = combine_vram_targets(workloads, preferred_vram)

    # Dedicated VRAM scoring is not applicable when
    # integrated graphics are explicitly required.
    if categorical_requirements.get("gpu_type") == ["integrated"]:
        effective_vram = None

    scored = calculate_advanced_scores(scored, effective_vram, preferred_resolution)

    # 5. Calculate the final Knowledge-Based score.
    final_weights = adjust_kb_weights(KB_WEIGHTS, priorities)

    scored = calculate_kb_score(scored, final_weights)

    # 6. Rank eligible products.
    return scored.sort_values(
        ["kb_score", "price_ron"],
        ascending=[False, True],
    ).reset_index(drop=True)
