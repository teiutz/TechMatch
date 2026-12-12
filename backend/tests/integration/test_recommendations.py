"""Integration tests for recommendation endpoints."""

import pytest
from fastapi.testclient import TestClient

# ============================================================
# 1. Questionnaire Fixture
# ============================================================


@pytest.fixture
def completed_questionnaire(
    client: TestClient,
    session_headers: dict[str, str],
) -> dict[str, str]:

    preferences = {
        "device_type": "Laptop",
        "budget": 8000,
        "budget_flexibility": 0.1,
        "workloads": {
            "Gaming": "Intensive",
            "Programming": "Moderate",
        },
        "priorities": ["High performance"],
        "numerical_requirements": {
            "ram_gb": 16,
            "storage_gb": 512,
        },
    }

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json=preferences,
    )

    assert response.status_code == 200

    return session_headers


# ============================================================
# 2. Similar Product Recommendations
# ============================================================


@pytest.mark.parametrize(
    "product_id, device_type",
    [
        (935, "Laptop"),
        (3, "Desktop"),
    ],
)
def test_similar_products_returns_valid_recommendations(
    client: TestClient,
    product_id: int,
    device_type: str,
):

    response = client.get(
        f"/api/products/{product_id}/similar",
        params={"top_n": 5},
    )

    assert response.status_code == 200

    data = response.json()
    items = data["items"]

    assert data["total"] == 5
    assert len(items) == 5

    assert all(item["device_type"] == device_type for item in items)

    assert all(item["product_id"] != product_id for item in items)

    assert all(item["recommendation_method"] == "content_based" for item in items)

    scores = [item["cb_score"] for item in items]

    assert all(0 <= score <= 1 for score in scores)
    assert scores == sorted(scores, reverse=True)

    assert all(item["explanations"] for item in items)


def test_similar_products_unknown_product_returns_404(
    client: TestClient,
):

    response = client.get("/api/products/999999/similar")

    assert response.status_code == 404


# ============================================================
# 3. Cold-Start Recommendations
# ============================================================


def test_recommendations_require_completed_questionnaire(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.get(
        "/api/recommendations",
        headers=session_headers,
    )

    assert response.status_code == 409


def test_cold_start_uses_knowledge_based_recommender(
    client: TestClient,
    completed_questionnaire: dict[str, str],
):

    response = client.get(
        "/api/recommendations",
        headers=completed_questionnaire,
        params={"top_n": 10},
    )

    assert response.status_code == 200

    data = response.json()
    items = data["items"]

    assert data["total"] == 10
    assert len(items) == 10

    for item in items:

        assert item["recommendation_method"] == "knowledge_based"

        assert item["cb_score"] is None
        assert 0 <= item["kb_score"] <= 1

        assert item["hybrid_score"] == pytest.approx(item["kb_score"])

        assert item["explanations"]


def test_recommendations_respect_hard_constraints(
    client: TestClient,
    completed_questionnaire: dict[str, str],
):

    response = client.get(
        "/api/recommendations",
        headers=completed_questionnaire,
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    for item in items:

        assert item["device_type"] == "Laptop"
        assert item["price_ron"] <= 8000 * 1.1
        assert item["ram_gb"] >= 16
        assert item["storage_gb"] >= 512


# ============================================================
# 4. Personalized Hybrid Recommendations
# ============================================================


def test_positive_feedback_activates_hybrid_recommender(
    client: TestClient,
    completed_questionnaire: dict[str, str],
):

    response = client.put(
        "/api/interactions/1285",
        headers=completed_questionnaire,
        json={"interaction_type": "like"},
    )

    assert response.status_code == 200

    response = client.get(
        "/api/recommendations",
        headers=completed_questionnaire,
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 10

    for item in items:

        assert item["recommendation_method"] == "hybrid"

        assert 0 <= item["kb_score"] <= 1
        assert 0 <= item["cb_score"] <= 1
        assert 0 <= item["hybrid_score"] <= 1

        expected_score = 0.4 * item["kb_score"] + 0.6 * item["cb_score"]

        assert item["hybrid_score"] == pytest.approx(expected_score)

        assert item["explanations"]

    scores = [item["hybrid_score"] for item in items]

    assert scores == sorted(scores, reverse=True)


def test_recommendations_exclude_interacted_products(
    client: TestClient,
    completed_questionnaire: dict[str, str],
):

    interactions = {
        1285: "like",
        935: "dislike",
    }

    for product_id, interaction_type in interactions.items():

        response = client.put(
            f"/api/interactions/{product_id}",
            headers=completed_questionnaire,
            json={"interaction_type": interaction_type},
        )

        assert response.status_code == 200

    response = client.get(
        "/api/recommendations",
        headers=completed_questionnaire,
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    recommended_ids = {item["product_id"] for item in items}

    assert recommended_ids.isdisjoint(interactions)


def test_dislikes_without_likes_preserve_kb_fallback(
    client: TestClient,
    completed_questionnaire: dict[str, str],
):

    response = client.put(
        "/api/interactions/935",
        headers=completed_questionnaire,
        json={"interaction_type": "dislike"},
    )

    assert response.status_code == 200

    response = client.get(
        "/api/recommendations",
        headers=completed_questionnaire,
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) > 0

    assert all(
        item["recommendation_method"] == "knowledge_based"
        and item["cb_score"] is None
        and item["product_id"] != 935
        for item in items
    )


# ============================================================
# 5. Empty Results
# ============================================================


def test_impossible_budget_returns_empty_recommendations(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json={
            "device_type": "Laptop",
            "budget": 1,
            "workloads": {
                "Office and study": "Basic",
            },
        },
    )

    assert response.status_code == 200

    response = client.get(
        "/api/recommendations",
        headers=session_headers,
    )

    assert response.status_code == 200

    assert response.json() == {
        "items": [],
        "total": 0,
    }


# ============================================================
# 6. Request Validation
# ============================================================


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/products/935/similar",
        "/api/recommendations",
    ],
)
@pytest.mark.parametrize("top_n", [0, 51])
def test_recommendation_endpoints_reject_invalid_top_n(
    client: TestClient,
    completed_questionnaire: dict[str, str],
    endpoint: str,
    top_n: int,
):

    response = client.get(
        endpoint,
        headers=completed_questionnaire,
        params={"top_n": top_n},
    )

    assert response.status_code == 422


def test_personalized_recommendations_require_session(
    client: TestClient,
):

    response = client.get("/api/recommendations")

    assert response.status_code == 422
