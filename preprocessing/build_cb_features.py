"""
Content-Based Feature Preprocessing.

Prepares normalized, encoded and weighted product feature
matrices for the Content-Based Recommendation Engine.

Executed offline whenever the product catalog is updated.
"""

import numpy as np
import pandas as pd

from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from pathlib import Path

# ============================================================
# 1. Configuration
# ============================================================

IDENTIFIER_COLUMNS = [
    "product_id",
    "product_name",
    "device_type",
]

NUMERICAL_FEATURES = [
    "price_ron",
    "cpu_benchmark_score",
    "gpu_benchmark_score",
    "ram_gb",
    "storage_gb",
    "gpu_vram_gb",
]

BINARY_FEATURES = [
    "has_dedicated_gpu",
]

CATEGORICAL_FEATURES = [
    "brand",
    "os_type",
]

LAPTOP_FEATURES = [
    "weight_kg",
    "display_size_inch",
    "display_megapixels",
]

LOG_FEATURES = [
    "price_ron",
    "cpu_benchmark_score",
    "gpu_benchmark_score",
]

LOG2_FEATURES = [
    "ram_gb",
    "storage_gb",
]

COMMON_COLUMNS = (
    IDENTIFIER_COLUMNS + NUMERICAL_FEATURES + BINARY_FEATURES + CATEGORICAL_FEATURES
)

CB_FEATURE_WEIGHTS = {
    "price_ron": 1.0,
    "cpu_benchmark_score": 1.0,
    "gpu_benchmark_score": 1.0,
    "ram_gb": 1.0,
    "storage_gb": 1.0,
    "gpu_vram_gb": 0.5,
    "has_dedicated_gpu": 0.5,
    "brand": 0.01,
    "os_type": 0.5,
    "weight_kg": 0.5,
    "display_size_inch": 0.5,
    "display_megapixels": 0.5,
}

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"

PRODUCTS_PATH = DATA_DIR / "products_final_features.csv"

MATRIX_FILENAMES = {
    "Laptop": "laptop_feature_matrix.csv",
    "Desktop": "desktop_feature_matrix.csv",
}

# ============================================================
# 2. Data Preparation
# ============================================================


def prepare_product_data(products: pd.DataFrame, device_type: str) -> pd.DataFrame:
    """
    Select products and relevant features for a device type.

    Laptop-specific features are excluded from desktop data.
    """

    if device_type not in ("Laptop", "Desktop"):
        raise ValueError("Invalid device type.")

    columns = COMMON_COLUMNS.copy()

    if device_type == "Laptop":
        columns += LAPTOP_FEATURES

    return products.loc[products["device_type"] == device_type, columns].copy()


# ============================================================
# 3. Feature Transformation
# ============================================================


def transform_numerical_features(
    data: pd.DataFrame,
) -> tuple[pd.DataFrame, MinMaxScaler]:
    """
    Apply logarithmic transformations and Min-Max
    normalization to numerical product features.
    """

    columns = NUMERICAL_FEATURES.copy()

    if data["device_type"].eq("Laptop").all():
        columns += LAPTOP_FEATURES

    transformed = data[columns].copy()

    # Represent missing dedicated graphics memory as zero.
    transformed["gpu_vram_gb"] = transformed["gpu_vram_gb"].fillna(0)

    # Logarithmic transformations.
    transformed[LOG_FEATURES] = np.log1p(transformed[LOG_FEATURES])

    transformed[LOG2_FEATURES] = np.log2(transformed[LOG2_FEATURES])

    # Min-Max normalization.
    scaler = MinMaxScaler()

    normalized = pd.DataFrame(
        scaler.fit_transform(transformed),
        columns=columns,
        index=data.index,
    )

    return normalized, scaler


def encode_categorical_features(
    data: pd.DataFrame,
) -> tuple[pd.DataFrame, OneHotEncoder]:
    """
    Convert categorical product features into
    one-hot encoded numerical features.
    """

    encoder = OneHotEncoder(
        sparse_output=False,
        handle_unknown="ignore",
    )

    encoded = encoder.fit_transform(data[CATEGORICAL_FEATURES])

    encoded_df = pd.DataFrame(
        encoded,
        columns=encoder.get_feature_names_out(CATEGORICAL_FEATURES),
        index=data.index,
    )

    return encoded_df, encoder


# ============================================================
# 4. Feature Matrix Construction
# ============================================================


def build_feature_matrix(
    data: pd.DataFrame, numerical: pd.DataFrame, categorical: pd.DataFrame
) -> pd.DataFrame:
    """
    Combine transformed features and apply feature weights.

    Each row represents a product identified by product_id.
    """

    matrix = pd.concat(
        [
            numerical,
            data[BINARY_FEATURES].astype(float),
            categorical,
        ],
        axis=1,
    )

    # Apply feature importance weights.
    for column in matrix.columns:

        if column.startswith("brand_"):
            weight = CB_FEATURE_WEIGHTS["brand"]

        elif column.startswith("os_type_"):
            weight = CB_FEATURE_WEIGHTS["os_type"]

        else:
            weight = CB_FEATURE_WEIGHTS[column]

        matrix[column] *= np.sqrt(weight)

    # Use product identifiers as the matrix index.
    matrix.index = data["product_id"].to_numpy()
    matrix.index.name = "product_id"

    return matrix


# ============================================================
# 5. Preprocessing Pipeline
# ============================================================


def build_device_feature_matrix(
    products: pd.DataFrame, device_type: str
) -> pd.DataFrame:
    """
    Build a complete weighted feature matrix for a
    specific device category.
    """

    data = prepare_product_data(products, device_type)

    if data.empty:
        raise ValueError(f"No products found for {device_type}.")

    numerical, _ = transform_numerical_features(data)

    categorical, _ = encode_categorical_features(data)

    matrix = build_feature_matrix(
        data,
        numerical,
        categorical,
    )

    return matrix


def build_cb_feature_matrices(products: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """
    Build separate Content-Based feature matrices
    for laptops and desktops.
    """

    return {
        "Laptop": build_device_feature_matrix(products, "Laptop"),
        "Desktop": build_device_feature_matrix(products, "Desktop"),
    }


# ============================================================
# 6. Matrix Export
# ============================================================


def export_feature_matrices(
    matrices: dict[str, pd.DataFrame], output_dir: Path
) -> None:
    """
    Export preprocessed feature matrices as CSV files.
    """

    output_dir.mkdir(parents=True, exist_ok=True)

    for device_type, matrix in matrices.items():

        filename = MATRIX_FILENAMES[device_type]

        output_path = output_dir / filename

        matrix.to_csv(output_path, index=True)

        print(f"{device_type}: {matrix.shape}")
        print(f"Saved to: {output_path}")


def main() -> None:
    """
    Load the product catalog, generate feature matrices
    and export them to CSV files.
    """

    products = pd.read_csv(PRODUCTS_PATH)

    matrices = build_cb_feature_matrices(products)

    export_feature_matrices(matrices, DATA_DIR)


if __name__ == "__main__":
    main()
