"""
Regression tests for Content-Based feature preprocessing.

Verify that the standalone preprocessing pipeline reproduces
the original notebook feature matrices.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from preprocessing.build_cb_features import (
    build_cb_feature_matrices,
)

# ============================================================
# 1. Configuration
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"


# ============================================================
# 2. Test Fixtures
# ============================================================


@pytest.fixture(scope="module")
def products():
    return pd.read_csv(DATA_DIR / "products_final_features.csv")


@pytest.fixture(scope="module")
def generated_matrices(products):
    return build_cb_feature_matrices(products)


# ============================================================
# 3. Regression Tests
# ============================================================


@pytest.mark.parametrize(
    "device_type, filename",
    [
        ("Laptop", "laptop_feature_matrix.csv"),
        ("Desktop", "desktop_feature_matrix.csv"),
    ],
)
def test_feature_matrix_matches_notebook(
    generated_matrices,
    device_type,
    filename,
):
    expected = pd.read_csv(
        DATA_DIR / filename,
        index_col="product_id",
    )

    actual = generated_matrices[device_type]

    pd.testing.assert_frame_equal(
        actual,
        expected,
        check_exact=False,
        rtol=1e-12,
        atol=1e-12,
    )


@pytest.mark.parametrize(
    "device_type",
    ["Laptop", "Desktop"],
)
def test_feature_matrix_product_ids(
    products,
    generated_matrices,
    device_type,
):
    matrix = generated_matrices[device_type]

    expected_ids = products.loc[
        products["device_type"] == device_type,
        "product_id",
    ]

    assert matrix.index.name == "product_id"
    assert matrix.index.is_unique
    assert set(matrix.index) == set(expected_ids)


@pytest.mark.parametrize(
    "device_type",
    ["Laptop", "Desktop"],
)
def test_feature_matrix_contains_finite_values(
    generated_matrices,
    device_type,
):
    matrix = generated_matrices[device_type]

    assert np.isfinite(matrix.to_numpy()).all()
