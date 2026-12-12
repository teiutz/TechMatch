"""Integration tests for product catalog endpoints."""

import pytest
from fastapi.testclient import TestClient

# ============================================================
# 1. Product Catalog and Pagination
# ============================================================


def test_catalog_returns_default_page(
    client: TestClient,
):

    response = client.get("/api/products")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1543
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert len(data["items"]) == 20


def test_catalog_pagination_returns_different_products(
    client: TestClient,
):

    first = client.get(
        "/api/products",
        params={"page": 1, "page_size": 10},
    )

    second = client.get(
        "/api/products",
        params={"page": 2, "page_size": 10},
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_ids = {item["product_id"] for item in first.json()["items"]}

    second_ids = {item["product_id"] for item in second.json()["items"]}

    assert len(first_ids) == 10
    assert len(second_ids) == 10
    assert first_ids.isdisjoint(second_ids)


def test_catalog_out_of_range_page_returns_empty_items(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={"page": 9999},
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 1543


# ============================================================
# 2. Product Filtering and Search
# ============================================================


@pytest.mark.parametrize(
    "device_type, expected_total",
    [
        ("Laptop", 914),
        ("Desktop", 629),
    ],
)
def test_catalog_filters_by_device_type(
    client: TestClient,
    device_type: str,
    expected_total: int,
):

    response = client.get(
        "/api/products",
        params={"device_type": device_type},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == expected_total

    assert all(item["device_type"] == device_type for item in data["items"])


def test_catalog_combines_numerical_filters(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={
            "max_price": 8000,
            "min_ram": 16,
            "min_storage": 512,
        },
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    assert all(
        item["price_ron"] <= 8000 and item["ram_gb"] >= 16 and item["storage_gb"] >= 512
        for item in items
    )


def test_catalog_filters_by_multiple_brands(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={
            "brands": ["lenovo", "asus"],
        },
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    assert all(item["brand"] in {"lenovo", "asus"} for item in items)


def test_catalog_filters_by_cpu_and_gpu_brand(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={
            "cpu_brands": ["AMD"],
            "gpu_brands": ["NVIDIA"],
        },
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    assert all(
        item["cpu_brand"] == "AMD" and item["gpu_brand"] == "NVIDIA" for item in items
    )


def test_catalog_search_is_case_insensitive(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={"search": "LeNoVo"},
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    assert all("lenovo" in item["product_name"].lower() for item in items)


def test_catalog_impossible_filter_returns_empty_items(
    client: TestClient,
):

    response = client.get(
        "/api/products",
        params={"max_price": 1},
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


# ============================================================
# 3. Product Sorting
# ============================================================


@pytest.mark.parametrize(
    "sort_by, field, descending",
    [
        ("price_asc", "price_ron", False),
        ("price_desc", "price_ron", True),
        ("cpu_desc", "cpu_benchmark_score", True),
        ("gpu_desc", "gpu_benchmark_score", True),
        ("ram_desc", "ram_gb", True),
    ],
)
def test_catalog_sorting(
    client: TestClient,
    sort_by: str,
    field: str,
    descending: bool,
):

    response = client.get(
        "/api/products",
        params={"sort_by": sort_by},
    )

    assert response.status_code == 200

    values = [item[field] for item in response.json()["items"]]

    assert len(values) > 0
    assert values == sorted(values, reverse=descending)


# ============================================================
# 4. Product Details
# ============================================================


def test_product_details_returns_correct_product(
    client: TestClient,
):

    response = client.get("/api/products/1")

    assert response.status_code == 200

    product = response.json()

    assert product["product_id"] == 1
    assert product["product_name"]
    assert product["price_ron"] > 0


def test_unknown_product_returns_404(
    client: TestClient,
):

    response = client.get("/api/products/999999")

    assert response.status_code == 404


# ============================================================
# 5. Dynamic Filter Options
# ============================================================


def test_filter_options_returns_valid_catalog_values(
    client: TestClient,
):

    response = client.get("/api/products/filters")

    assert response.status_code == 200

    data = response.json()

    assert set(data["device_types"]) == {"Laptop", "Desktop"}

    assert len(data["brands"]) > 0

    assert len(data["brands"]) == len(set(data["brands"]))

    assert "Intel" in data["cpu_brands"]
    assert "AMD" in data["cpu_brands"]
    assert "NVIDIA" in data["gpu_brands"]

    assert data["min_price"] > 0
    assert data["max_price"] >= data["min_price"]


# ============================================================
# 6. Request Validation
# ============================================================


@pytest.mark.parametrize(
    "params",
    [
        {"page": 0},
        {"page_size": 101},
        {"device_type": "Tablet"},
        {"sort_by": "invalid"},
        {"min_price": 5000, "max_price": 3000},
    ],
)
def test_catalog_rejects_invalid_parameters(
    client: TestClient,
    params: dict,
):

    response = client.get(
        "/api/products",
        params=params,
    )

    assert response.status_code == 422
