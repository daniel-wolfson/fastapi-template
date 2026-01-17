import pytest
import os
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient

from main import app
from app.storage import DATA_DIR, DATA_FILE


@pytest.fixture(scope="function")
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def clean_test_data():
    """Clean up test data before and after each test."""
    # Setup: Remove test data file if it exists
    if DATA_FILE.exists():
        DATA_FILE.unlink()
    
    yield
    
    # Teardown: Clean up after test
    if DATA_FILE.exists():
        DATA_FILE.unlink()


def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "timestamp" in data


def test_get_issues_empty(client):
    """Test getting issues when none exist."""
    response = client.get("/api/v1/issues")
    assert response.status_code == 200
    assert response.json() == []


def test_create_issue(client):
    """Test creating a new issue."""
    issue_data = {
        "title": "Test Issue",
        "description": "This is a test issue",
        "priority": "high"
    }
    
    response = client.post("/api/v1/issues", json=issue_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == "Test Issue"
    assert data["description"] == "This is a test issue"
    assert data["priority"] == "high"
    assert data["status"] == "open"
    assert "id" in data


def test_create_issue_validation_error(client):
    """Test creating an issue with invalid data."""
    # Title too short (min 3 chars)
    issue_data = {
        "title": "AB",
        "description": "This is a test issue",
        "priority": "high"
    }
    
    response = client.post("/api/v1/issues", json=issue_data)
    assert response.status_code == 422  # Validation error


def test_get_issue_by_id(client):
    """Test getting a specific issue by ID."""
    # First create an issue
    issue_data = {
        "title": "Test Issue",
        "description": "This is a test issue",
        "priority": "medium"
    }
    create_response = client.post("/api/v1/issues", json=issue_data)
    issue_id = create_response.json()["id"]
    
    # Now get that issue
    response = client.get(f"/api/v1/issues/{issue_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == issue_id
    assert data["title"] == "Test Issue"


def test_get_issue_not_found(client):
    """Test getting an issue that doesn't exist."""
    response = client.get("/api/v1/issues/nonexistent-id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_issue(client):
    """Test updating an existing issue."""
    # First create an issue
    issue_data = {
        "title": "Original Title",
        "description": "Original description",
        "priority": "low"
    }
    create_response = client.post("/api/v1/issues", json=issue_data)
    issue_id = create_response.json()["id"]
    
    # Update the issue
    update_data = {
        "title": "Updated Title",
        "status": "in_progress"
    }
    response = client.put(f"/api/v1/issues/{issue_id}", json=update_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "in_progress"
    assert data["description"] == "Original description"  # Unchanged


def test_update_issue_not_found(client):
    """Test updating an issue that doesn't exist."""
    update_data = {
        "title": "Updated Title"
    }
    response = client.put("/api/v1/issues/nonexistent-id", json=update_data)
    assert response.status_code == 404


def test_delete_issue(client):
    """Test deleting an issue."""
    # First create an issue
    issue_data = {
        "title": "Issue to Delete",
        "description": "This will be deleted",
        "priority": "low"
    }
    create_response = client.post("/api/v1/issues", json=issue_data)
    issue_id = create_response.json()["id"]
    
    # Delete the issue
    response = client.delete(f"/api/v1/issues/{issue_id}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = client.get(f"/api/v1/issues/{issue_id}")
    assert get_response.status_code == 404


def test_delete_issue_not_found(client):
    """Test deleting an issue that doesn't exist."""
    response = client.delete("/api/v1/issues/nonexistent-id")
    assert response.status_code == 404


def test_pagination(client):
    """Test pagination of issues."""
    # Create multiple issues
    for i in range(15):
        issue_data = {
            "title": f"Issue {i}",
            "description": f"Description {i}",
            "priority": "medium"
        }
        client.post("/api/v1/issues", json=issue_data)
    
    # Get first page (default limit is 10)
    response = client.get("/api/v1/issues?page=1&limit=10")
    assert response.status_code == 200
    assert len(response.json()) == 10
    
    # Get second page
    response = client.get("/api/v1/issues?page=2&limit=10")
    assert response.status_code == 200
    assert len(response.json()) == 5


def test_filter_by_status(client):
    """Test filtering issues by status."""
    # Create issues with different statuses
    issue1 = {
        "title": "Open Issue",
        "description": "This is open",
        "priority": "low"
    }
    issue2 = {
        "title": "Closed Issue",
        "description": "This is closed",
        "priority": "high"
    }
    
    # Create and update issues
    response1 = client.post("/api/v1/issues", json=issue1)
    issue2_id = client.post("/api/v1/issues", json=issue2).json()["id"]
    client.put(f"/api/v1/issues/{issue2_id}", json={"status": "closed"})
    
    # Filter by status
    response = client.get("/api/v1/issues?status_filter=open")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert all(issue["status"] == "open" for issue in data)


def test_filter_by_priority(client):
    """Test filtering issues by priority."""
    # Create issues with different priorities
    issue1 = {
        "title": "High Priority Issue",
        "description": "Urgent",
        "priority": "high"
    }
    issue2 = {
        "title": "Low Priority Issue",
        "description": "Not urgent",
        "priority": "low"
    }
    
    client.post("/api/v1/issues", json=issue1)
    client.post("/api/v1/issues", json=issue2)
    
    # Filter by priority
    response = client.get("/api/v1/issues?priority=high")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["priority"] == "high"


def test_default_priority(client):
    """Test that default priority is 'medium'."""
    issue_data = {
        "title": "Issue without priority",
        "description": "Priority should default to medium"
    }
    
    response = client.post("/api/v1/issues", json=issue_data)
    assert response.status_code == 201
    assert response.json()["priority"] == "medium"


def test_issue_status_always_open_on_creation(client):
    """Test that new issues always start with 'open' status."""
    issue_data = {
        "title": "New Issue",
        "description": "Should be open",
        "priority": "low"
    }
    
    response = client.post("/api/v1/issues", json=issue_data)
    assert response.status_code == 201
    assert response.json()["status"] == "open"
