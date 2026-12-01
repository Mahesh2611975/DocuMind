"""Tests for the DocuMind health-check endpoint."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client() -> Iterator[TestClient]:
    """Create one in-process test client per test."""
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint_returns_expected_payload(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "app": "DocuMind",
        "status": "healthy",
        "version": "1.0.0",
    }


def test_openapi_metadata_matches_application_settings(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    info = schema["info"]

    assert info["title"] == "DocuMind"
    assert (
        info["description"]
        == "Enterprise Knowledge Assistant powered by RAG, LangGraph and local LLMs."
    )
    assert info["version"] == "1.0.0"
    assert "/api/v1/health" in schema["paths"]


def test_swagger_docs_load(client: TestClient) -> None:
    response = client.get("/docs")

    assert response.status_code == 200
    assert "swagger-ui" in response.text.lower()
