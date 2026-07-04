"""Runtime commit pipeline.

Only this module may call WorkspaceStore.append_event; other layers route
through commit_domain_event.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import NoneType
from typing import Final, Protocol, TypeAlias, assert_never

from superinterviewer.runtime.state_guard import StateDecision, StateGuard


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]

_FORBIDDEN_PAYLOAD_FIELDS: Final = (
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
)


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


class WorkspaceStore(Protocol):
    def append_event(self, event: DomainEvent) -> None: ...

    def rebuild_state(self, session_id: str) -> SessionState: ...


class _StateGuardCommand:
    def __init__(self, command_role: str) -> None:
        self.command_role = command_role


class _StateGuardState:
    def __init__(self, lifecycle_state: str, blocking_issue: str | None) -> None:
        self.lifecycle_state = lifecycle_state
        self.blocking_issue = blocking_issue


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_id: str
    event_type: str
    session_id: str
    sequence: int
    payload: dict[str, JsonValue]


@dataclass(frozen=True, slots=True)
class CommitRequest:
    event: DomainEvent
    command: SessionCommand
    current_state: SessionState
    store: WorkspaceStore
    accepted_review_id: str


@dataclass(frozen=True, slots=True)
class CommitRejectedError(Exception):
    reason: str
    field: str | None = None

    def __str__(self) -> str:
        match self.field:
            case str() as field:
                return f"{field}: {self.reason}"
            case None:
                return self.reason
            case unreachable:
                assert_never(unreachable)


class _StateCommitAdapter:
    @staticmethod
    def to_domain_event(event: DomainEvent, accepted_review_id: str) -> DomainEvent:
        if not accepted_review_id.strip():
            raise CommitRejectedError(
                field="accepted_review_id",
                reason="accepted review evidence is required before commit",
            )
        return event


def commit_domain_event(request: CommitRequest) -> SessionState:
    event = _StateCommitAdapter.to_domain_event(
        request.event,
        request.accepted_review_id,
    )
    decision = StateGuard.evaluate(
        _StateGuardCommand(request.command.command_role),
        _StateGuardState(
            request.current_state.lifecycle_state,
            request.current_state.blocking_issue,
        ),
    )
    match decision:
        case StateDecision.ALLOWED:
            pass
        case StateDecision.BLOCKED | StateDecision.READ_ONLY:
            raise CommitRejectedError(
                field="state_guard",
                reason=f"StateGuard returned {decision.value}",
            )
        case unreachable:
            assert_never(unreachable)

    forbidden_path = _find_forbidden_payload_key(event.payload, "payload")
    if forbidden_path is not None:
        raise CommitRejectedError(
            field=forbidden_path,
            reason="DomainEvent payload contains a flow-control field",
        )

    request.store.append_event(event)
    return request.store.rebuild_state(event.session_id)


def _find_forbidden_payload_key(value: JsonValue, path: str) -> str | None:
    match value:
        case dict() as data:
            for key, child in data.items():
                child_path = _join_path(path, key)
                if key in _FORBIDDEN_PAYLOAD_FIELDS:
                    return child_path
                found = _find_forbidden_payload_key(child, child_path)
                if found is not None:
                    return found
            return None
        case list() as items:
            for index, item in enumerate(items):
                found = _find_forbidden_payload_key(item, f"{path}[{index}]")
                if found is not None:
                    return found
            return None
        case _:
            return None


def _join_path(prefix: str, key: str) -> str:
    return f"{prefix}.{key}" if prefix else key


__all__ = (
    "CommitRejectedError",
    "CommitRequest",
    "DomainEvent",
    "JsonValue",
    "SessionCommand",
    "SessionState",
    "WorkspaceStore",
    "commit_domain_event",
)
