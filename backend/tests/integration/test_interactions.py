"""Integration tests for product feedback interactions."""

import pytest
from fastapi.testclient import TestClient

# ============================================================
# 1. Interaction Creation and Retrieval
# ============================================================


def test_new_session_has_no_interactions(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.get(
        "/api/interactions",
        headers=session_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "interaction_type",
    ["like", "dislike"],
)
def test_create_interaction(
    client: TestClient,
    session_headers: dict[str, str],
    interaction_type: str,
):

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json={"interaction_type": interaction_type},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == 1
    assert data["interaction_type"] == interaction_type
    assert data["updated_at"] is not None


def test_retrieve_saved_interactions(
    client: TestClient,
    session_headers: dict[str, str],
):

    expected = {
        1: "like",
        3: "dislike",
    }

    for product_id, interaction_type in expected.items():

        response = client.put(
            f"/api/interactions/{product_id}",
            headers=session_headers,
            json={"interaction_type": interaction_type},
        )

        assert response.status_code == 200

    response = client.get(
        "/api/interactions",
        headers=session_headers,
    )

    assert response.status_code == 200

    actual = {item["product_id"]: item["interaction_type"] for item in response.json()}

    assert actual == expected
    assert len(response.json()) == 2


# ============================================================
# 2. Interaction Updates
# ============================================================


@pytest.mark.parametrize(
    "initial_type, updated_type",
    [
        ("like", "dislike"),
        ("dislike", "like"),
        ("like", "like"),
    ],
)
def test_interaction_update_does_not_create_duplicates(
    client: TestClient,
    session_headers: dict[str, str],
    initial_type: str,
    updated_type: str,
):

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json={"interaction_type": initial_type},
    )

    assert response.status_code == 200

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json={"interaction_type": updated_type},
    )

    assert response.status_code == 200
    assert response.json()["interaction_type"] == updated_type

    response = client.get(
        "/api/interactions",
        headers=session_headers,
    )

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 1
    assert items[0]["product_id"] == 1
    assert items[0]["interaction_type"] == updated_type


# ============================================================
# 3. Interaction Deletion
# ============================================================


def test_delete_interaction_removes_feedback(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json={"interaction_type": "like"},
    )

    assert response.status_code == 200

    response = client.delete(
        "/api/interactions/1",
        headers=session_headers,
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(
        "/api/interactions",
        headers=session_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_delete_nonexistent_interaction_is_idempotent(
    client: TestClient,
    session_headers: dict[str, str],
):

    for _ in range(2):

        response = client.delete(
            "/api/interactions/1",
            headers=session_headers,
        )

        assert response.status_code == 204


# ============================================================
# 4. Session Isolation
# ============================================================


def test_interactions_are_isolated_between_sessions(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json={"interaction_type": "like"},
    )

    assert response.status_code == 200

    response = client.post("/api/sessions")

    assert response.status_code == 201

    second_headers = {
        "X-Session-ID": response.json()["session_id"],
    }

    try:
        response = client.get(
            "/api/interactions",
            headers=second_headers,
        )

        assert response.status_code == 200
        assert response.json() == []

        response = client.put(
            "/api/interactions/1",
            headers=second_headers,
            json={"interaction_type": "dislike"},
        )

        assert response.status_code == 200

        response = client.get(
            "/api/interactions",
            headers=session_headers,
        )

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["interaction_type"] == "like"

    finally:
        response = client.delete(
            "/api/sessions/current",
            headers=second_headers,
        )

        assert response.status_code == 204


# ============================================================
# 5. Request Validation
# ============================================================


@pytest.mark.parametrize(
    "payload",
    [
        {"interaction_type": "favorite"},
        {},
        {"interaction_type": "like", "unknown_field": True},
    ],
)
def test_invalid_interaction_is_rejected(
    client: TestClient,
    session_headers: dict[str, str],
    payload: dict,
):

    response = client.put(
        "/api/interactions/1",
        headers=session_headers,
        json=payload,
    )

    assert response.status_code == 422


def test_interaction_with_unknown_product_returns_404(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.put(
        "/api/interactions/999999",
        headers=session_headers,
        json={"interaction_type": "like"},
    )

    assert response.status_code == 404


def test_interactions_require_session_header(
    client: TestClient,
):

    response = client.get("/api/interactions")

    assert response.status_code == 422
