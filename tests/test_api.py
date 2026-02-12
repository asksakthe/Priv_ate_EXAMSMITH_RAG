"""Test API endpoints"""

import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_health():
    """Test health check"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "mongodb" in data

def test_get_chapters():
    """Test get chapters endpoint"""
    response = client.get("/retrieve/chapters")
    assert response.status_code == 200
    data = response.json()
    assert "chapters" in data
