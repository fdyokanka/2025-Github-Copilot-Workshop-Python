from __future__ import annotations
from datetime import datetime, timezone
from typing import Protocol

class ClockProtocol(Protocol):
    def now(self) -> datetime: ...

class SystemClock:
    def now(self) -> datetime:
        # UTC基準で統一。必要なら後でTZ変換。
        return datetime.now(timezone.utc)

class FixedClock:
    def __init__(self, fixed: datetime):
        self._fixed = fixed
    def now(self) -> datetime:
        return self._fixed

class AdvancingClock:
    def __init__(self, start: datetime):
        self._current = start
    def advance(self, seconds: int):
        from datetime import timedelta
        self._current += timedelta(seconds=seconds)
    def now(self) -> datetime:
        return self._current
