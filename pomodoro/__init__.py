from flask import Flask, jsonify, render_template
from .clock import SystemClock
from .id_generator import UUIDGenerator
from .settings import Settings
from .repository import InMemoryRepository
from .dto import SessionDTO
from .services import PomodoroService
from .exceptions import ActiveSessionExists, SessionNotFound, InvalidTransition
from flask import Blueprint, request
from datetime import datetime


def create_app(settings: Settings | None = None) -> Flask:
    # Point Flask to the project-level templates and static directories
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    cfg = settings or Settings()
    app.config["POMODORO_SETTINGS"] = cfg

    # DI コンポーネント
    clock = SystemClock()
    id_gen = UUIDGenerator()
    repo = InMemoryRepository()
    service = PomodoroService(repo, clock, id_gen, cfg)
    app.config["POMODORO_SERVICE"] = service

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/settings/defaults")
    def default_settings():
        s: Settings = app.config["POMODORO_SETTINGS"]
        return {
            "focus_minutes_default": s.focus_minutes_default,
            "short_break_minutes": s.short_break_minutes,
            "long_break_minutes": s.long_break_minutes,
            "long_break_every_n_focus": s.long_break_every_n_focus,
        }

    api = Blueprint("api", __name__, url_prefix="/api")

    @api.post("/session/focus")
    def start_focus():
        data = request.get_json(silent=True) or {}
        minutes = data.get("duration_minutes")
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        s = svc.start_focus(minutes=minutes)
        return _session_payload(svc, s), 201

    @api.post("/session/break")
    def start_break():
        data = request.get_json(silent=True) or {}
        short = data.get("short", True)
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        s = svc.start_break(short=short)
        return _session_payload(svc, s), 201

    @api.post("/session/<session_id>/complete")
    def complete(session_id: str):
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        s = svc.complete(session_id)
        return _session_payload(svc, s)

    @api.post("/session/<session_id>/cancel")
    def cancel(session_id: str):
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        s = svc.cancel(session_id)
        return _session_payload(svc, s)

    @api.get("/session/active")
    def active():
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        s = svc.active_session()
        if not s:
            return {"session": None, "remaining_seconds": 0}
        return {"session": _session_payload(svc, s)["session"], "remaining_seconds": svc.remaining_seconds_for_active()}

    @api.get("/stats/daily")
    def stats_daily():
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        date_str = request.args.get("date")
        target_date = None
        if date_str:
            try:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return {"error": "invalid_date", "message": "date format must be YYYY-MM-DD"}, 400
        stats = svc.daily_stats(target_date)
        return {
            "date": stats.date.isoformat(),
            "focus_seconds": stats.focus_seconds,
            "completed_focus_count": stats.completed_focus_count,
            "break_seconds": stats.break_seconds,
            "long_break_count": stats.long_break_count,
        }

    @api.get("/plan/next")
    def next_phase():
        svc: PomodoroService = app.config["POMODORO_SERVICE"]
        decision = svc.next_phase()
        return {
            "next_type": decision.next_type,
            "reason": decision.reason,
            "is_long_break": decision.is_long_break,
        }

    app.register_blueprint(api)

    @app.errorhandler(ActiveSessionExists)
    def handle_active_conflict(e):
        return jsonify({"error": "active_session_exists", "message": str(e)}), 409

    @app.errorhandler(SessionNotFound)
    def handle_not_found(e):
        return jsonify({"error": "session_not_found", "message": str(e)}), 404

    @app.errorhandler(InvalidTransition)
    def handle_invalid_transition(e):
        return jsonify({"error": "invalid_transition", "message": str(e)}), 409

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "not_found", "message": str(e)}), 404

    return app


def _session_payload(service: PomodoroService, s: SessionDTO):
    remaining = 0
    if s.status == "active":
        remaining = service.remaining_seconds_for_active()
    return {
        "session": {
            "id": s.id,
            "type": s.type,
            "start_time": s.start_time.isoformat(),
            "end_time": s.end_time.isoformat() if s.end_time else None,
            "planned_duration_sec": s.planned_duration_sec,
            "status": s.status,
        },
        "remaining_seconds": remaining,
    }
