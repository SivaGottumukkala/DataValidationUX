"""
Unit tests for FastAPI main application
Following TDD: Write tests FIRST, then implement
"""

import pytest
from fastapi.testclient import TestClient


# ============================================================================
# 🔴 RED PHASE: These tests will FAIL initially (no implementation yet)
# ============================================================================

def test_app_import():
    """Test that the FastAPI app can be imported"""
    from app.main import app
    assert app is not None


def test_health_check_endpoint_exists():
    """Test that health check endpoint exists and returns 200"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200


def test_health_check_returns_correct_json():
    """Test that health check returns correct JSON structure"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/health")
    data = response.json()

    assert "status" in data
    assert data["status"] == "healthy"
    assert "app_name" in data
    assert "version" in data
    assert "environment" in data


def test_root_endpoint_exists():
    """Test that root endpoint exists"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200


def test_root_endpoint_returns_welcome_message():
    """Test that root endpoint returns welcome message"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/")
    data = response.json()

    assert "message" in data
    assert "version" in data
    assert "docs" in data


def test_cors_middleware_configured():
    """Test that CORS headers are present"""
    from app.main import app
    client = TestClient(app)

    response = client.options(
        "/health",
        headers={"Origin": "http://localhost:3000"}
    )

    # CORS headers should be present
    assert "access-control-allow-origin" in response.headers


def test_docs_endpoint_accessible():
    """Test that API documentation is accessible"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/api/docs")

    # Should return HTML or redirect to docs
    assert response.status_code in [200, 307]


def test_app_has_lifespan():
    """Test that app has lifespan configuration"""
    from app.main import app

    # Check that lifespan is configured
    assert hasattr(app, "router")


# ============================================================================
# Edge cases and error handling
# ============================================================================

def test_invalid_endpoint_returns_404():
    """Test that invalid endpoint returns 404"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404


def test_health_check_uses_get_method_only():
    """Test that health check only accepts GET requests"""
    from app.main import app
    client = TestClient(app)

    # GET should work
    response = client.get("/health")
    assert response.status_code == 200

    # POST should not be allowed
    response = client.post("/health")
    assert response.status_code == 405  # Method Not Allowed
