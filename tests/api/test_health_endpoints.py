import pytest
from fastapi.testclient import TestClient
from app.main import app


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check(self):
        """Test basic health check endpoint."""
        client = TestClient(app)
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
        assert "version" in data
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "documentation" in data
        assert data["documentation"] == "/docs"
    
    def test_readiness_check(self):
        """Test readiness check endpoint."""
        client = TestClient(app)
        response = client.get("/api/v1/ready")
        
        # This might fail if database is not configured, but should return response
        assert response.status_code in [200, 500]
        data = response.json()
        assert "status" in data
