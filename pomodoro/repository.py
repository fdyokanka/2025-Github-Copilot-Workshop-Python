from __future__ import annotations
from typing import Protocol, List, Optional, Iterable
from datetime import date
from .dto import SessionDTO

class PomodoroRepository(Protocol):
    def create_session(self, session: SessionDTO) -> SessionDTO: ...
    def update_session(self, session: SessionDTO) -> SessionDTO: ...
    def get_session(self, session_id: str) -> Optional[SessionDTO]: ...
    def list_sessions(self, for_date: Optional[date] = None) -> List[SessionDTO]: ...
    def active_session(self) -> Optional[SessionDTO]: ...

class InMemoryRepository:
    def __init__(self):
        self._sessions: List[SessionDTO] = []

    def create_session(self, session: SessionDTO) -> SessionDTO:
        if any(s.id == session.id for s in self._sessions):
            raise ValueError("Session ID already exists")
        self._sessions.append(session)
        return session

    def update_session(self, session: SessionDTO) -> SessionDTO:
        for i, s in enumerate(self._sessions):
            if s.id == session.id:
                self._sessions[i] = session
                return session
        raise ValueError("Session not found for update")

    def get_session(self, session_id: str) -> Optional[SessionDTO]:
        for s in self._sessions:
            if s.id == session_id:
                return s
        return None

    def list_sessions(self, for_date: Optional[date] = None) -> List[SessionDTO]:
        if for_date is None:
            return list(self._sessions)
        return [s for s in self._sessions if s.start_time.date() == for_date]

    def active_session(self) -> Optional[SessionDTO]:
        for s in reversed(self._sessions):  # 最近のものを優先
            if s.status == "active":
                return s
        return None
