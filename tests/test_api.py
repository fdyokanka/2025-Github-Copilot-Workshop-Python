import json
from datetime import datetime, timezone
from pomodoro import create_app
from pomodoro.settings import Settings

def test_api_focus_start_and_complete():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    # start focus
    resp = client.post("/api/session/focus", json={})
    assert resp.status_code == 201
    data = resp.get_json()
    sid = data["session"]["id"]
    assert data["session"]["type"] == "focus"
    # complete
    resp2 = client.post(f"/api/session/{sid}/complete")
    assert resp2.status_code == 200
    data2 = resp2.get_json()
    assert data2["session"]["status"] == "completed"


def test_api_active_empty():
    app = create_app()
    client = app.test_client()
    resp = client.get("/api/session/active")
    assert resp.status_code == 200
    assert resp.get_json()["session"] is None


def test_api_conflict():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    client.post("/api/session/focus")
    resp2 = client.post("/api/session/focus")
    assert resp2.status_code == 409
    body = resp2.get_json()
    assert body["error"] == "active_session_exists"


def test_api_daily_stats():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    # start + complete one focus
    r = client.post("/api/session/focus")
    sid = r.get_json()["session"]["id"]
    client.post(f"/api/session/{sid}/complete")
    stats = client.get("/api/stats/daily")
    assert stats.status_code == 200
    data = stats.get_json()
    assert data["completed_focus_count"] == 1
