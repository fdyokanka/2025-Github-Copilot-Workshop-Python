from datetime import datetime, timezone, timedelta
from pomodoro.phase_logic import decide_next_phase, remaining_seconds, Settings, FOCUS, SHORT_BREAK, LONG_BREAK
from pomodoro.dto import SessionDTO

# ヘルパーで簡易Session作成

def make_session(id: str, type_: str, start: datetime, end: datetime | None, planned: int, status: str) -> SessionDTO:
    return SessionDTO(id=id, type=type_, start_time=start, end_time=end, planned_duration_sec=planned, status=status)


def test_decide_next_phase_short_break_after_focus():
    now = datetime.now(timezone.utc)
    s1 = make_session("1", FOCUS, now - timedelta(minutes=25), now, 1500, "completed")
    decision = decide_next_phase([s1], Settings(long_break_every_n_focus=4))
    assert decision.next_type == SHORT_BREAK
    assert not decision.is_long_break


def test_decide_next_phase_long_break_on_threshold():
    now = datetime.now(timezone.utc)
    sessions = []
    for i in range(4):
        start = now - timedelta(minutes=(i+1)*25)
        end = start + timedelta(minutes=25)
        sessions.append(make_session(str(i), FOCUS, start, end, 1500, "completed"))
    decision = decide_next_phase(sessions, Settings(long_break_every_n_focus=4))
    assert decision.next_type == LONG_BREAK
    assert decision.is_long_break


def test_decide_next_phase_focus_after_break():
    now = datetime.now(timezone.utc)
    focus_s = make_session("1", FOCUS, now - timedelta(minutes=25), now - timedelta(minutes=20), 1500, "completed")
    break_s = make_session("2", SHORT_BREAK, now - timedelta(minutes=5), now, 300, "completed")
    decision = decide_next_phase([focus_s, break_s], Settings())
    assert decision.next_type == FOCUS
    assert not decision.is_long_break


def test_remaining_seconds_positive_and_floor():
    start = datetime.now(timezone.utc) - timedelta(seconds=10)
    remaining = remaining_seconds(start, 30, datetime.now(timezone.utc))
    assert 19 <= remaining <= 20  # 計測誤差許容


def test_remaining_seconds_zero_when_elapsed_exceeds():
    start = datetime.now(timezone.utc) - timedelta(seconds=100)
    remaining = remaining_seconds(start, 30, datetime.now(timezone.utc))
    assert remaining == 0
