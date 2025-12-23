import pytest
import json
from fastapi.testclient import TestClient

def test_get_activities(client: TestClient):
    """Test getting all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()

    # Check that we have activities
    assert isinstance(data, dict)
    assert len(data) > 0

    # Check structure of first activity
    first_activity = next(iter(data.values()))
    assert "description" in first_activity
    assert "schedule" in first_activity
    assert "max_participants" in first_activity
    assert "participants" in first_activity
    assert isinstance(first_activity["participants"], list)

def test_signup_for_activity(client: TestClient):
    """Test signing up for an activity"""
    # First get activities to find a valid activity name
    response = client.get("/activities")
    activities = response.json()
    activity_name = list(activities.keys())[0]

    # Test successful signup
    signup_data = {"email": "test@example.com"}
    response = client.post(f"/activities/{activity_name}/signup", json=signup_data)
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "test@example.com" in data["message"]
    assert activity_name in data["message"]

    # Verify the participant was added
    response = client.get("/activities")
    activities = response.json()
    assert "test@example.com" in activities[activity_name]["participants"]

def test_signup_duplicate_email(client: TestClient):
    """Test signing up with an email that's already registered"""
    # First get activities
    response = client.get("/activities")
    activities = response.json()
    activity_name = list(activities.keys())[0]

    # Sign up once
    signup_data = {"email": "duplicate@example.com"}
    client.post(f"/activities/{activity_name}/signup", json=signup_data)

    # Try to sign up again
    response = client.post(f"/activities/{activity_name}/signup", json=signup_data)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"]

def test_signup_invalid_activity(client: TestClient):
    """Test signing up for a non-existent activity"""
    signup_data = {"email": "test@example.com"}
    response = client.post("/activities/NonExistentActivity/signup", json=signup_data)
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_unregister_from_activity(client: TestClient):
    """Test unregistering from an activity"""
    # First get activities and sign up
    response = client.get("/activities")
    activities = response.json()
    activity_name = list(activities.keys())[0]

    signup_data = {"email": "unregister@example.com"}
    client.post(f"/activities/{activity_name}/signup", json=signup_data)

    # Now unregister
    unregister_data = {"email": "unregister@example.com"}
    response = client.request("DELETE", f"/activities/{activity_name}/unregister", 
                            content=json.dumps(unregister_data),
                            headers={"Content-Type": "application/json"})
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "unregister@example.com" in data["message"]

    # Verify the participant was removed
    response = client.get("/activities")
    activities = response.json()
    assert "unregister@example.com" not in activities[activity_name]["participants"]

def test_unregister_not_signed_up(client: TestClient):
    """Test unregistering an email that's not signed up"""
    # First get activities
    response = client.get("/activities")
    activities = response.json()
    activity_name = list(activities.keys())[0]

    # Try to unregister without being signed up
    unregister_data = {"email": "notsignedup@example.com"}
    response = client.request("DELETE", f"/activities/{activity_name}/unregister", 
                            content=json.dumps(unregister_data),
                            headers={"Content-Type": "application/json"})
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "not signed up" in data["detail"]

def test_unregister_invalid_activity(client: TestClient):
    """Test unregistering from a non-existent activity"""
    unregister_data = {"email": "test@example.com"}
    response = client.request("DELETE", "/activities/NonExistentActivity/unregister", 
                            content=json.dumps(unregister_data),
                            headers={"Content-Type": "application/json"})
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "Activity not found" in data["detail"]

def test_root_redirect(client: TestClient):
    """Test that root path redirects to static index"""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307  # Temporary redirect
    assert "/static/index.html" in response.headers.get("location", "")