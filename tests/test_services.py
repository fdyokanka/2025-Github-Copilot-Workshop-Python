from datetime import datetime, timezone, timedelta
import pytest
from pomodoro.services import PomodoroService
from pomodoro.repository import InMemoryRepository
from pomodoro.clock import AdvancingClock
from pomodoro.id_generator import IncrementalIdGenerator
from pomodoro.settings import Settings
from pomodoro.exceptions import ActiveSessionExists, SessionNotFound, InvalidTransition
from pomodoro.phase_logic import FOCUS, SHORT_BREAK, LONG_BREAK


def make_service(start_time: datetime):
    clock = AdvancingClock(start_time)
    repo = InMemoryRepository()
    id_gen = IncrementalIdGenerator("sid")
    settings = Settings(focus_minutes_default=1, short_break_minutes=1, long_break_minutes=2, long_break_every_n_focus=2)
    return PomodoroService(repo, clock, id_gen, settings), clock


def test_start_focus_and_complete():
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    svc, clock = make_service(base)
    s = svc.start_focus()
    assert s.type == FOCUS and s.status == "active"
    # advance time
    clock.advance(60)
    completed = svc.complete(s.id)
    assert completed.status == "completed"
    stats = svc.daily_stats(base.date())
    assert stats.focus_seconds >= 60
    assert stats.completed_focus_count == 1


def test_active_session_conflict():
    base = datetime(2025, 1, 2, tzinfo=timezone.utc)
    svc, _ = make_service(base)
    svc.start_focus()
    with pytest.raises(ActiveSessionExists):
        svc.start_focus()


def test_cancel_session():
    base = datetime(2025, 1, 3, tzinfo=timezone.utc)
    svc, clock = make_service(base)
    s = svc.start_focus()
    clock.advance(30)
    canceled = svc.cancel(s.id)
    assert canceled.status == "canceled"
    stats = svc.daily_stats(base.date())
    assert stats.focus_seconds == 0  # canceled を集計に含めない


def test_complete_idempotent():
    base = datetime(2025, 1, 4, tzinfo=timezone.utc)
    svc, clock = make_service(base)
    s = svc.start_focus()
    clock.advance(10)
    first = svc.complete(s.id)
    second = svc.complete(s.id)
    assert first.id == second.id
    assert second.status == "completed"


def test_session_not_found():
    base = datetime(2025, 1, 5, tzinfo=timezone.utc)
    svc, _ = make_service(base)
    with pytest.raises(SessionNotFound):
        svc.complete("nope")


def test_invalid_cancel_transition():
    base = datetime(2025, 1, 6, tzinfo=timezone.utc)
    svc, clock = make_service(base)
    s = svc.start_focus()
    clock.advance(5)
    svc.complete(s.id)
    with pytest.raises(InvalidTransition):
        svc.cancel(s.id)


def test_long_break_decision():
    base = datetime(2025, 1, 7, tzinfo=timezone.utc)
    svc, clock = make_service(base)
    # 1回目集中
    f1 = svc.start_focus()
    clock.advance(60)
    svc.complete(f1.id)
    # 1回目後 → short break 判定
    decision1 = svc.next_phase()
    assert decision1.next_type == SHORT_BREAK
    # short break 実行 & 完了
    b1 = svc.start_break(short=True)
    clock.advance(60)
    svc.complete(b1.id)
    # 2回目集中
    f2 = svc.start_focus()
    clock.advance(60)
    svc.complete(f2.id)
    # 閾値達成 → long break 判定
    decision2 = svc.next_phase()
    assert decision2.next_type == LONG_BREAK and decision2.is_long_break
