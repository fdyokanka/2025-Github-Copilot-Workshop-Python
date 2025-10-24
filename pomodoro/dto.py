from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

SessionType = str  # 'focus' | 'short_break' | 'long_break'
SessionStatus = str  # 'active' | 'completed' | 'canceled'

@dataclass(frozen=True)
class SessionDTO:
    id: str
    type: SessionType
    start_time: datetime
    end_time: Optional[datetime]
    planned_duration_sec: int
    status: SessionStatus

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    @property
    def actual_duration_sec(self) -> int:
        if self.end_time is None:
            return 0
        return int((self.end_time - self.start_time).total_seconds())

@dataclass(frozen=True)
class DailyStatsDTO:
    date: date
    focus_seconds: int
    completed_focus_count: int
    break_seconds: int
    long_break_count: int

@dataclass(frozen=True)
class PhaseDecisionDTO:
    next_type: SessionType
    reason: str
    is_long_break: bool
