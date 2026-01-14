"""Integration tests for health check endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Create test client."""
    return TestClient(app)


@pytest.mark.integration
def test_health_check(client: TestClient) -> None:
    """Test health check endpoint returns 200 OK."""
    response = client.get("/api/health")

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"
    assert "timestamp" in data


@pytest.mark.integration
def test_root_endpoint(client: TestClient) -> None:
    """Test root endpoint returns API information."""
    response = client.get("/api")

    assert response.status_code == 200
    data = response.json()

    assert data["name"] == "QuizBuilder Pro API"
    assert data["version"] == "0.1.0"
    assert data["docs"] == "/api/docs"


@pytest.mark.integration
def test_openapi_docs_available(client: TestClient) -> None:
    """Test that OpenAPI documentation is available."""
    response = client.get("/api/openapi.json")

    assert response.status_code == 200
    data = response.json()

    assert data["info"]["title"] == "QuizBuilder Pro API"
    assert data["info"]["version"] == "0.1.0"
