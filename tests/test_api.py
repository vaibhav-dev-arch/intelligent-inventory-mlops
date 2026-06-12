"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "mlflow" in data

def test_get_inventory_items():
    """Test getting inventory items."""
    response = client.get("/api/v1/inventory")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_inventory_item():
    """Test creating an inventory item."""
    item_data = {
        "name": "Test Product",
        "sku": "TEST-001",
        "category": "Test",
        "current_stock": 100,
        "min_stock": 10,
        "max_stock": 1000,
        "unit_price": 29.99,
        "supplier": "Test Supplier",
        "location": "Test Warehouse"
    }
    response = client.post("/api/v1/inventory", json=item_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == item_data["name"]
    assert data["sku"] == item_data["sku"]

def test_get_inventory_item():
    """Test getting a specific inventory item."""
    # First create an item
    item_data = {
        "name": "Test Product 2",
        "sku": "TEST-002",
        "category": "Test",
        "current_stock": 50,
        "min_stock": 5,
        "max_stock": 500,
        "unit_price": 19.99
    }
    create_response = client.post("/api/v1/inventory", json=item_data)
    item_id = create_response.json()["id"]
    
    # Then get it
    response = client.get(f"/api/v1/inventory/{item_id}")
    assert response.status_code == 200
    assert response.json()["id"] == item_id

