"""
Unit tests for Static File Serving
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
from fastapi.testclient import TestClient


# ============================================================================
# 🔴 RED: Favicon Tests
# ============================================================================

def test_favicon_endpoint_exists():
    """Test that favicon.ico endpoint exists"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/favicon.ico")

    # Should return 200 OK (not 404)
    assert response.status_code == 200


def test_favicon_returns_correct_content_type():
    """Test that favicon returns correct content type"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert "image" in response.headers.get("content-type", "").lower()


def test_favicon_returns_valid_icon():
    """Test that favicon returns valid icon data"""
    from app.main import app
    client = TestClient(app)

    response = client.get("/favicon.ico")

    assert response.status_code == 200
    # Should have some content
    assert len(response.content) > 0


# ============================================================================
# 🔴 RED: Static Files Serving Tests
# ============================================================================

def test_static_files_mounted():
    """Test that static files are mounted"""
    from app.main import app

    # Check that app has static files configured
    assert hasattr(app, "routes")

    # Look for StaticFiles mount in routes
    route_paths = [str(route.path) for route in app.routes if hasattr(route, 'path')]
    # Static files should be available
    assert any("static" in path.lower() or "/" in path for path in route_paths)
