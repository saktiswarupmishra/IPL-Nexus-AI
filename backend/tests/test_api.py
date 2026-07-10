"""
IPL Intelligence Hub - API Tests

Tests for core API endpoints: root, health, models, and auth registration.
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test the root endpoint returns app info."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "IPL Intelligence Hub"
    assert data["version"] == "1.0.0"
    assert data["status"] == "running"
    assert "docs" in data


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test the health endpoint responds."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data


@pytest.mark.asyncio
async def test_prediction_models_endpoint():
    """Test the prediction models list endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/predict/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert len(data["models"]) == 4
    model_names = [m["name"] for m in data["models"]]
    assert "xgboost" in model_names
    assert "random_forest" in model_names


@pytest.mark.asyncio
async def test_register_missing_fields():
    """Test registration with missing fields returns 422."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/auth/register", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_missing_fields():
    """Test login with missing fields returns 422."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/auth/login", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_protected_endpoint_no_token():
    """Test that /api/auth/me requires authentication."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/auth/me")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_openapi_docs():
    """Test the OpenAPI docs are accessible."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/docs")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_openapi_schema():
    """Test the OpenAPI JSON schema is accessible."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "IPL Intelligence Hub"
    assert "/api/auth/register" in schema["paths"]
    assert "/api/analytics/dashboard" in schema["paths"]
    assert "/api/predict/match-winner" in schema["paths"]
    assert "/api/ai/chat" in schema["paths"]
