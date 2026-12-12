"""
Tests for the Content-Based Recommendation Engine.
"""

import numpy as np
import pandas as pd
import pytest

from preprocessing.build_cb_features import (
    COMMON_COLUMNS,
    LAPTOP_FEATURES,
    prepare_product_data,
)

# ============================================================
# 1. Test Fixtures
# ============================================================


@pytest.fixture
def sample_products():

    return pd.DataFrame(
        {
            "product_id": [1, 2, 3, 4],
            "product_name": [
                "Office Laptop",
                "Gaming Laptop",
                "Gaming Desktop",
                "Apple Laptop",
            ],
            "device_type": ["Laptop", "Laptop", "Desktop", "Laptop"],
            "price_ron": [3000, 5500, 4500, 7000],
            "brand": ["lenovo", "asus", "hp", "apple"],
            "os_type": ["Windows", "Windows", "Windows", "macOS"],
            "cpu_benchmark_score": [10000, 18000, 35000, 25000],
            "gpu_benchmark_score": [1000, 10000, 25000, 5000],
            "ram_gb": [8, 16, 32, 16],
            "storage_gb": [512, 1000, 1000, 512],
            "gpu_vram_gb": [np.nan, 8, 12, np.nan],
            "has_dedicated_gpu": [0, 1, 1, 0],
            "weight_kg": [1.3, 2.6, np.nan, 1.5],
            "display_size_inch": [14.0, 16.0, np.nan, 13.0],
            "display_megapixels": [2.0736, 3.6864, np.nan, 8.2944],
        }
    )


# ============================================================
# 2. Data Preparation Tests
# ============================================================


def test_prepare_laptop_data(sample_products):

    result = prepare_product_data(sample_products, "Laptop")

    assert result["product_id"].tolist() == [1, 2, 4]

    assert result["device_type"].eq("Laptop").all()

    assert result.columns.tolist() == (COMMON_COLUMNS + LAPTOP_FEATURES)


def test_prepare_desktop_data(sample_products):

    result = prepare_product_data(sample_products, "Desktop")

    assert result["product_id"].tolist() == [3]

    assert result["device_type"].eq("Desktop").all()

    assert result.columns.tolist() == COMMON_COLUMNS

    assert not any(feature in result.columns for feature in LAPTOP_FEATURES)


def test_prepare_product_data_invalid_device_type(sample_products):

    with pytest.raises(ValueError, match="Invalid device type."):
        prepare_product_data(sample_products, "Tablet")


def test_prepare_product_data_preserves_input(sample_products):

    original = sample_products.copy(deep=True)

    result = prepare_product_data(sample_products, "Laptop")

    result["price_ron"] = 0

    pd.testing.assert_frame_equal(sample_products, original)
