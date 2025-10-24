from datetime import datetime, timezone, timedelta
from pomodoro.dto import SessionDTO
from pomodoro.phase_logic import FOCUS


def test_session_dto_is_active_true_when_no_end_time_and_active_status():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    s = SessionDTO(id="x", type=FOCUS, start_time=start, end_time=None, planned_duration_sec=1500, status="active")
    assert s.is_active


def test_session_dto_is_active_false_when_completed():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    end = start + timedelta(minutes=25)
    s = SessionDTO(id="x", type=FOCUS, start_time=start, end_time=end, planned_duration_sec=1500, status="completed")
    assert not s.is_active


def test_actual_duration_sec_zero_for_active():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    s = SessionDTO(id="x", type=FOCUS, start_time=start, end_time=None, planned_duration_sec=1500, status="active")
    assert s.actual_duration_sec == 0


def test_actual_duration_sec_calculated_for_completed():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    end = start + timedelta(seconds=123)
    s = SessionDTO(id="x", type=FOCUS, start_time=start, end_time=end, planned_duration_sec=1500, status="completed")
    assert s.actual_duration_sec == 123


def test_actual_duration_sec_none_for_canceled_without_end_time():
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    # Some canceled sessions may still record end_time; here ensure None returns 0 not length
    s = SessionDTO(id="x", type=FOCUS, start_time=start, end_time=None, planned_duration_sec=1500, status="canceled")
    assert s.actual_duration_sec == 0
