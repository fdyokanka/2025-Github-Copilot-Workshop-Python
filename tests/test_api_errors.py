from pomodoro import create_app
from pomodoro.settings import Settings


def test_invalid_date_param_stats():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    r = client.get("/api/stats/daily?date=2025-13-99")
    assert r.status_code == 400
    body = r.get_json()
    assert body["error"] == "invalid_date"


def test_cancel_without_active():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    r = client.post("/api/session/doesnotexist/cancel")
    assert r.status_code == 404
    body = r.get_json()
    assert body["error"] == "session_not_found"


def test_complete_without_active():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    r = client.post("/api/session/doesnotexist/complete")
    assert r.status_code == 404
    body = r.get_json()
    assert body["error"] == "session_not_found"


def test_start_break_conflict_with_active_focus():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    client.post("/api/session/focus")
    r = client.post("/api/session/break", json={"short": True})
    assert r.status_code == 409
    body = r.get_json()
    assert body["error"] == "active_session_exists"
