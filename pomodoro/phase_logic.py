from __future__ import annotations
from datetime import datetime
from typing import Iterable
from .dto import SessionDTO, PhaseDecisionDTO

FOCUS = "focus"
SHORT_BREAK = "short_break"
LONG_BREAK = "long_break"

class Settings:
    def __init__(self, focus_minutes_default: int = 25, short_break_minutes: int = 5,
                 long_break_minutes: int = 15, long_break_every_n_focus: int = 4):
        self.focus_minutes_default = focus_minutes_default
        self.short_break_minutes = short_break_minutes
        self.long_break_minutes = long_break_minutes
        self.long_break_every_n_focus = long_break_every_n_focus


def decide_next_phase(sessions: Iterable[SessionDTO], settings: Settings) -> PhaseDecisionDTO:
    """過去セッションから次のフェーズ種別を決定する。
    完了済みFocus数が閾値に達したタイミングで long break を返す。
    直前が break なら focus に戻る。
    """
    completed_focus = 0
    last_type = None
    for s in sessions:
        if s.type == FOCUS and s.status == "completed":
            completed_focus += 1
        last_type = s.type

    if last_type in (SHORT_BREAK, LONG_BREAK):
        # 休憩後は常に集中に戻る
        return PhaseDecisionDTO(next_type=FOCUS, reason="Break finished → Focus", is_long_break=False)

    # 直前が集中: 閾値判定
    if completed_focus > 0 and completed_focus % settings.long_break_every_n_focus == 0:
        return PhaseDecisionDTO(next_type=LONG_BREAK, reason="Focus cycles reached threshold", is_long_break=True)
    else:
        return PhaseDecisionDTO(next_type=SHORT_BREAK, reason="Regular short break", is_long_break=False)


def remaining_seconds(start: datetime, planned_duration_sec: int, now: datetime) -> int:
    """残り時間(秒)。負になった場合は0を返す。"""
    elapsed = (now - start).total_seconds()
    remaining = int(planned_duration_sec - elapsed)
    return remaining if remaining > 0 else 0
