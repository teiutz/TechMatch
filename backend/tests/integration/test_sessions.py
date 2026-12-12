"""Integration tests for anonymous session management."""

from uuid import UUID, uuid4

from fastapi.testclient import TestClient

# ============================================================
# 1. Session Creation
# ============================================================


def test_create_session_returns_valid_uuid(
    client: TestClient,
    session_headers: dict[str, str],
):

    session_id = session_headers["X-Session-ID"]

    assert str(UUID(session_id)) == session_id


def test_sessions_have_unique_identifiers(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.post("/api/sessions")

    assert response.status_code == 201

    second_session_id = response.json()["session_id"]

    try:
        assert second_session_id != session_headers["X-Session-ID"]

    finally:
        client.delete(
            "/api/sessions/current",
            headers={"X-Session-ID": second_session_id},
        )


# ============================================================
# 2. Session Retrieval and Validation
# ============================================================


def test_retrieve_session_returns_correct_session(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.get(
        "/api/sessions/current",
        headers=session_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["session_id"] == session_headers["X-Session-ID"]
    assert data["created_at"] is not None


def test_missing_session_header_returns_422(
    client: TestClient,
):

    response = client.get("/api/sessions/current")

    assert response.status_code == 422


def test_invalid_session_uuid_returns_422(
    client: TestClient,
):

    response = client.get(
        "/api/sessions/current",
        headers={"X-Session-ID": "invalid-uuid"},
    )

    assert response.status_code == 422


def test_unknown_session_returns_404(
    client: TestClient,
):

    response = client.get(
        "/api/sessions/current",
        headers={"X-Session-ID": str(uuid4())},
    )

    assert response.status_code == 404


# ============================================================
# 3. Session Deletion
# ============================================================


def test_delete_session_removes_session(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.delete(
        "/api/sessions/current",
        headers=session_headers,
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(
        "/api/sessions/current",
        headers=session_headers,
    )

    assert response.status_code == 404


def test_deleted_session_cannot_access_preferences(
    client: TestClient,
    session_headers: dict[str, str],
):

    response = client.delete(
        "/api/sessions/current",
        headers=session_headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/api/preferences",
        headers=session_headers,
    )

    assert response.status_code == 404
