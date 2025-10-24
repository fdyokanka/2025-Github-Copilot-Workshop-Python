import uuid
from typing import Protocol

class IdGeneratorProtocol(Protocol):
    def new_id(self) -> str: ...

class UUIDGenerator:
    def new_id(self) -> str:
        return str(uuid.uuid4())

class FixedIdGenerator:
    def __init__(self, fixed: str = "fixed-id"):
        self._fixed = fixed
    def new_id(self) -> str:
        return self._fixed

class IncrementalIdGenerator:
    def __init__(self, prefix: str = "sid"):
        self._prefix = prefix
        self._counter = 0
    def new_id(self) -> str:
        self._counter += 1
        return f"{self._prefix}-{self._counter}"
