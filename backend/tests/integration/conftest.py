"""Shared fixtures for API integration tests."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

# ============================================================
# 1. Application Test Client
# ============================================================


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:

    with TestClient(app) as test_client:
        yield test_client


# ============================================================
# 2. Temporary Anonymous Session
# ============================================================


@pytest.fixture
def session_headers(
    client: TestClient,
) -> Iterator[dict[str, str]]:

    response = client.post("/api/sessions")

    assert response.status_code == 201

    session_id = response.json()["session_id"]

    headers = {
        "X-Session-ID": session_id,
    }

    try:
        yield headers

    finally:
        response = client.delete(
            "/api/sessions/current",
            headers=headers,
        )

        assert response.status_code in (204, 404)
