class PomodoroError(Exception):
    """Base class for domain errors."""

class ActiveSessionExists(PomodoroError):
    pass

class SessionNotFound(PomodoroError):
    pass

class InvalidTransition(PomodoroError):
    pass
