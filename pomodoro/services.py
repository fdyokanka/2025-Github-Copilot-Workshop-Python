from __future__ import annotations
from datetime import datetime, timezone, date
from typing import Optional, Iterable

from .dto import SessionDTO, DailyStatsDTO, PhaseDecisionDTO
from .repository import PomodoroRepository
from .exceptions import ActiveSessionExists, SessionNotFound, InvalidTransition
from .clock import ClockProtocol
from .id_generator import IdGeneratorProtocol
from .settings import Settings
from .phase_logic import decide_next_phase, FOCUS, SHORT_BREAK, LONG_BREAK, remaining_seconds

class PomodoroService:
    def __init__(self, repo: PomodoroRepository, clock: ClockProtocol, id_gen: IdGeneratorProtocol, settings: Settings):
        self.repo = repo
        self.clock = clock
        self.id_gen = id_gen
        self.settings = settings

    def start_focus(self, minutes: Optional[int] = None) -> SessionDTO:
        if self.repo.active_session():
            raise ActiveSessionExists("Another session is active")
        dur_min = minutes or self.settings.focus_minutes_default
        session = SessionDTO(
            id=self.id_gen.new_id(),
            type=FOCUS,
            start_time=self.clock.now(),
            end_time=None,
            planned_duration_sec=dur_min * 60,
            status="active",
        )
        return self.repo.create_session(session)

    def start_break(self, short: bool = True) -> SessionDTO:
        if self.repo.active_session():
            raise ActiveSessionExists("Another session is active")
        minutes = self.settings.short_break_minutes if short else self.settings.long_break_minutes
        session_type = SHORT_BREAK if short else LONG_BREAK
        session = SessionDTO(
            id=self.id_gen.new_id(),
            type=session_type,
            start_time=self.clock.now(),
            end_time=None,
            planned_duration_sec=minutes * 60,
            status="active",
        )
        return self.repo.create_session(session)

    def complete(self, session_id: str) -> SessionDTO:
        session = self.repo.get_session(session_id)
        if not session:
            raise SessionNotFound(session_id)
        if session.status != "active":
            # 冪等: 既にcompletedならそのまま返す
            return session
        finished = SessionDTO(
            id=session.id,
            type=session.type,
            start_time=session.start_time,
            end_time=self.clock.now(),
            planned_duration_sec=session.planned_duration_sec,
            status="completed",
        )
        return self.repo.update_session(finished)

    def cancel(self, session_id: str) -> SessionDTO:
        session = self.repo.get_session(session_id)
        if not session:
            raise SessionNotFound(session_id)
        if session.status != "active":
            raise InvalidTransition("Cannot cancel non-active session")
        canceled = SessionDTO(
            id=session.id,
            type=session.type,
            start_time=session.start_time,
            end_time=self.clock.now(),
            planned_duration_sec=session.planned_duration_sec,
            status="canceled",
        )
        return self.repo.update_session(canceled)

    def active_session(self) -> Optional[SessionDTO]:
        return self.repo.active_session()

    def daily_stats(self, for_date: Optional[date] = None) -> DailyStatsDTO:
        d = for_date or self.clock.now().date()
        sessions = self.repo.list_sessions(for_date=d)
        focus_seconds = 0
        completed_focus_count = 0
        break_seconds = 0
        long_break_count = 0
        for s in sessions:
            if s.status != "completed":
                continue
            dur = s.actual_duration_sec
            if s.type == FOCUS:
                focus_seconds += dur
                completed_focus_count += 1
            elif s.type == SHORT_BREAK:
                break_seconds += dur
            elif s.type == LONG_BREAK:
                break_seconds += dur
                long_break_count += 1
        return DailyStatsDTO(date=d, focus_seconds=focus_seconds, completed_focus_count=completed_focus_count, break_seconds=break_seconds, long_break_count=long_break_count)

    def next_phase(self) -> PhaseDecisionDTO:
        # 全セッションから判定 (最適化は後段)
        sessions = self.repo.list_sessions()
        return decide_next_phase(sessions, self.settings)

    def remaining_seconds_for_active(self) -> int:
        s = self.repo.active_session()
        if not s:
            return 0
        return remaining_seconds(s.start_time, s.planned_duration_sec, self.clock.now())
