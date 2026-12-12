"""Integration tests for application availability."""

from fastapi.testclient import TestClient

# ============================================================
# 1. Application Availability
# ============================================================


def test_root_returns_application_status(
    client: TestClient,
):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "TechMatch"
    assert response.json()["status"] == "running"


def test_health_confirms_database_connection(
    client: TestClient,
):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["database"] == "connected"


# ============================================================
# 2. API Documentation
# ============================================================


def test_openapi_specification_is_available(
    client: TestClient,
):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    specification = response.json()

    assert specification["info"]["title"] == "TechMatch API"

    expected_paths = {
        "/api/sessions",
        "/api/sessions/current",
        "/api/products",
        "/api/products/filters",
        "/api/products/{product_id}",
        "/api/products/{product_id}/similar",
        "/api/preferences",
        "/api/preferences/options",
        "/api/interactions",
        "/api/interactions/{product_id}",
        "/api/recommendations",
    }

    assert expected_paths.issubset(specification["paths"])


# ============================================================
# 3. Session Fixture
# ============================================================


def test_session_fixture_creates_valid_session(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.get(
        "/api/sessions/current",
        headers=session_headers,
    )

    assert response.status_code == 200

    assert response.json()["session_id"] == session_headers["X-Session-ID"]
