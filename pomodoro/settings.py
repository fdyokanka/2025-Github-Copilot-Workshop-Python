from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    focus_minutes_default: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    long_break_every_n_focus: int = 4
