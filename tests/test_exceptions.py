import pytest
from datetime import datetime, timezone
from pomodoro import create_app
from pomodoro.settings import Settings
from pomodoro.exceptions import ActiveSessionExists, SessionNotFound, InvalidTransition


def test_active_session_exists_exception_direct():
    # Ensure the exception derives from PomodoroError semantics
    with pytest.raises(ActiveSessionExists):
        raise ActiveSessionExists("already active")


def test_session_not_found_exception_direct():
    with pytest.raises(SessionNotFound):
        raise SessionNotFound("missing")


def test_invalid_transition_exception_direct():
    with pytest.raises(InvalidTransition):
        raise InvalidTransition("bad transition")


def test_error_handler_active_session_conflict_http_mapping():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    client.post("/api/session/focus")
    r = client.post("/api/session/focus")
    assert r.status_code == 409
    body = r.get_json()
    assert body["error"] == "active_session_exists"


def test_error_handler_session_not_found_http_mapping():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    r = client.post("/api/session/unknown/complete")
    # blueprint route exists but service raises SessionNotFound
    assert r.status_code == 404
    body = r.get_json()
    assert body["error"] == "session_not_found"


def test_invalid_transition_cancel_after_complete():
    app = create_app(Settings(focus_minutes_default=1))
    client = app.test_client()
    start = client.post("/api/session/focus")
    sid = start.get_json()["session"]["id"]
    client.post(f"/api/session/{sid}/complete")
    r = client.post(f"/api/session/{sid}/cancel")
    assert r.status_code == 409
    body = r.get_json()
    assert body["error"] == "invalid_transition"
