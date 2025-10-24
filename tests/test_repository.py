from datetime import datetime, timezone, timedelta
from pomodoro.repository import InMemoryRepository
from pomodoro.dto import SessionDTO
from pomodoro.phase_logic import FOCUS, SHORT_BREAK


def make_session(idx: int, type_: str, start: datetime, duration_sec: int, status: str = "active"):
    end = None if status == "active" else start + timedelta(seconds=duration_sec)
    return SessionDTO(
        id=f"s{idx}",
        type=type_,
        start_time=start,
        end_time=end,
        planned_duration_sec=duration_sec,
        status=status,
    )


def test_create_and_list_order():
    repo = InMemoryRepository()
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    # create three sessions out of chronological id order
    s1 = make_session(1, FOCUS, base, 60, status="completed")
    s2 = make_session(2, SHORT_BREAK, base + timedelta(minutes=1), 300, status="completed")
    s3 = make_session(3, FOCUS, base + timedelta(minutes=5), 60, status="active")
    repo.create_session(s2)
    repo.create_session(s1)
    repo.create_session(s3)
    sessions = repo.list_sessions()
    # ensure order preserved as insertion order (list_sessions without date returns stored order)
    assert [s.id for s in sessions] == ["s2", "s1", "s3"]


def test_active_session_returns_only_active():
    repo = InMemoryRepository()
    base = datetime(2025, 1, 2, tzinfo=timezone.utc)
    completed = make_session(1, FOCUS, base, 60, status="completed")
    active = make_session(2, FOCUS, base + timedelta(minutes=1), 60, status="active")
    repo.create_session(completed)
    repo.create_session(active)
    a = repo.active_session()
    assert a is not None and a.id == active.id


def test_active_session_none_when_no_active():
    repo = InMemoryRepository()
    base = datetime(2025, 1, 3, tzinfo=timezone.utc)
    repo.create_session(make_session(1, FOCUS, base, 60, status="completed"))
    assert repo.active_session() is None


def test_update_persists_changes():
    repo = InMemoryRepository()
    base = datetime(2025, 1, 4, tzinfo=timezone.utc)
    s = make_session(1, FOCUS, base, 120, status="active")
    repo.create_session(s)
    # simulate completion by creating a new instance (dataclass is frozen)
    completed = SessionDTO(
        id=s.id,
        type=s.type,
        start_time=s.start_time,
        end_time=s.start_time + timedelta(seconds=120),
        planned_duration_sec=s.planned_duration_sec,
        status="completed",
    )
    repo.update_session(completed)
    stored = repo.get_session(s.id)
    assert stored.status == "completed" and stored.end_time is not None
