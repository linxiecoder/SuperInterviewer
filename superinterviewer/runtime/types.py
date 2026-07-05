from __future__ import annotations

from typing import Protocol


class SessionCommand(Protocol):
    @property
    def command_role(self) -> str: ...


class SessionState(Protocol):
    @property
    def lifecycle_state(self) -> str: ...

    @property
    def blocking_issue(self) -> str | None: ...

    @property
    def last_event_id(self) -> str | None: ...

    @property
    def last_sequence(self) -> int: ...


__all__ = ("SessionCommand", "SessionState")
