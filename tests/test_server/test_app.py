import pytest


def test_start_session_success(client):
    response = client.post("/start-session", json={"session_id": "abc123"})
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "started"
    assert data["session_id"] == "abc123"


def test_start_session_missing_body(client):
    response = client.post("/start-session")
    assert response.status_code == 400


def test_start_session_missing_session_id(client):
    response = client.post("/start-session", json={})
    assert response.status_code == 400


def test_start_session_empty_session_id(client):
    response = client.post("/start-session", json={"session_id": "   "})
    assert response.status_code == 400


def test_start_session_already_active(client):
    client.post("/start-session", json={"session_id": "abc123"})
    response = client.post("/start-session", json={"session_id": "xyz789"})
    assert response.status_code == 409


def test_end_session_success(client):
    client.post("/start-session", json={"session_id": "abc123"})
    response = client.post("/end-session", json={"session_id": "abc123"})
    assert response.status_code == 200


def test_end_session_returns_required_fields(client):
    client.post("/start-session", json={"session_id": "abc123"})
    response = client.post("/end-session", json={"session_id": "abc123"})
    data = response.get_json()
    assert "session_id" in data
    assert "duration_seconds" in data
    assert "distraction_events" in data
    assert "total_distraction_seconds" in data
    assert "focus_score" in data


def test_end_session_no_active_session(client):
    response = client.post("/end-session", json={"session_id": "abc123"})
    assert response.status_code == 404


def test_end_session_wrong_session_id(client):
    client.post("/start-session", json={"session_id": "abc123"})
    response = client.post("/end-session", json={"session_id": "wrong-id"})
    assert response.status_code == 409


def test_end_session_missing_session_id(client):
    response = client.post("/end-session", json={})
    assert response.status_code == 400
