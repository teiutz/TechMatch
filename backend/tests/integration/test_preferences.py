"""Integration tests for questionnaire preferences."""

import pytest
from fastapi.testclient import TestClient

# ============================================================
# 1. Test Data
# ============================================================


@pytest.fixture
def valid_preferences() -> dict:

    return {
        "device_type": "Laptop",
        "budget": 6000,
        "budget_flexibility": 0.1,
        "workloads": {
            "Gaming": "Intensive",
            "Programming": "Moderate",
        },
        "priorities": ["High performance"],
        "preferred_ram": 16,
        "preferred_storage": 512,
    }


# ============================================================
# 2. Preference Retrieval and Persistence
# ============================================================


def test_new_session_has_no_preferences(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.get(
        "/api/preferences",
        headers=session_headers,
    )

    assert response.status_code == 200
    assert response.json() is None


def test_save_preferences_returns_valid_data(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
):

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json=valid_preferences,
    )

    assert response.status_code == 200

    data = response.json()

    for key, value in valid_preferences.items():
        assert data[key] == value


def test_saved_preferences_can_be_retrieved(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
):

    saved = client.put(
        "/api/preferences",
        headers=session_headers,
        json=valid_preferences,
    )

    retrieved = client.get(
        "/api/preferences",
        headers=session_headers,
    )

    assert saved.status_code == 200
    assert retrieved.status_code == 200
    assert retrieved.json() == saved.json()


def test_updating_preferences_replaces_previous_values(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
):

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json=valid_preferences,
    )

    assert response.status_code == 200

    updated_preferences = {
        "device_type": "Desktop",
        "budget": 9000,
        "workloads": {
            "AI and ML": "Intensive",
        },
    }

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json=updated_preferences,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["device_type"] == "Desktop"
    assert data["budget"] == 9000
    assert data["workloads"] == {"AI and ML": "Intensive"}

    assert data["priorities"] == []
    assert data["preferred_ram"] is None
    assert data["budget_flexibility"] == 0.0


# ============================================================
# 3. Session Isolation
# ============================================================


def test_preferences_are_isolated_between_sessions(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
):

    saved = client.put(
        "/api/preferences",
        headers=session_headers,
        json=valid_preferences,
    )

    assert saved.status_code == 200

    response = client.post("/api/sessions")

    assert response.status_code == 201

    second_headers = {
        "X-Session-ID": response.json()["session_id"],
    }

    try:
        response = client.get(
            "/api/preferences",
            headers=second_headers,
        )

        assert response.status_code == 200
        assert response.json() is None

    finally:
        response = client.delete(
            "/api/sessions/current",
            headers=second_headers,
        )

        assert response.status_code == 204


# ============================================================
# 4. Questionnaire Options
# ============================================================


def test_preference_options_returns_supported_choices(
    client: TestClient,
):

    response = client.get("/api/preferences/options")

    assert response.status_code == 200

    data = response.json()

    assert set(data["device_types"]) == {"Laptop", "Desktop"}

    assert set(data["workloads"]) == {
        "Office and study",
        "Everyday use",
        "Gaming",
        "Photo editing",
        "Video editing and 3D",
        "Programming",
        "AI and ML",
    }

    assert set(data["intensities"]) == {"Basic", "Moderate", "Intensive"}

    assert data["budget_flexibilities"] == [0.0, 0.1, 0.2]

    assert len(data["brands"]) > 0
    assert 16 in data["ram_options"]
    assert 512 in data["storage_options"]
    assert 8 in data["vram_options"]


# ============================================================
# 5. Preference Validation
# ============================================================


@pytest.mark.parametrize(
    "invalid_values",
    [
        {"device_type": "Tablet"},
        {"budget": -1000},
        {"budget_flexibility": 0.5},
        {"workloads": {}},
        {"workloads": {"Unknown workload": "Basic"}},
        {"workloads": {"Gaming": "Extreme"}},
        {"preferred_ram": -16},
        {"budget": None, "budget_flexibility": 0.1},
        {"priorities": ["Portability", "Portability"]},
        {
            "priorities": [
                "High performance",
                "Affordable price",
            ]
        },
        {
            "priorities": [
                "High performance",
                "Portability",
                "RAM and storage",
            ]
        },
        {
            "device_type": "Desktop",
            "portability": "Very important",
        },
        {
            "categorical_requirements": {
                "gpu_type": ["integrated"],
            },
            "preferred_vram": 8,
        },
        {"unknown_field": True},
    ],
)
def test_invalid_preferences_are_rejected(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
    invalid_values: dict,
):

    payload = {
        **valid_preferences,
        **invalid_values,
    }

    response = client.put(
        "/api/preferences",
        headers=session_headers,
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_update_preserves_saved_preferences(
    client: TestClient,
    session_headers: dict[str, str],
    valid_preferences: dict,
):

    saved = client.put(
        "/api/preferences",
        headers=session_headers,
        json=valid_preferences,
    )

    assert saved.status_code == 200

    invalid = client.put(
        "/api/preferences",
        headers=session_headers,
        json={
            **valid_preferences,
            "budget": -1000,
        },
    )

    assert invalid.status_code == 422

    retrieved = client.get(
        "/api/preferences",
        headers=session_headers,
    )

    assert retrieved.status_code == 200
    assert retrieved.json() == saved.json()
