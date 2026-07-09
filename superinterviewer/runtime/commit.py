"""Runtime commit pipeline.

Only this module may call WorkspaceStore.append_event; other layers route
through commit_domain_event.
"""

from __future__ import annotations

from datetime import UTC, datetime
from dataclasses import dataclass
from types import NoneType
from typing import Final, Protocol, TypeAlias, assert_never

from superinterviewer.runtime.state_guard import StateDecision, StateGuard
from superinterviewer.runtime.types import SessionCommand, SessionState

JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
ReviewResult: TypeAlias = JsonObject

_FORBIDDEN_PAYLOAD_FIELDS: Final = (
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
)
_DIRECT_COMMIT_EVENT_TYPES: Final = ("session_created", "answer_submitted", "session_ended")


class _StateGuardCommand:
    def __init__(self, command_role: str) -> None:
        self.command_role = command_role


class _StateGuardState:
    def __init__(
        self,
        lifecycle_state: str,
        blocking_issue: str | None,
        last_event_id: str | None,
        last_sequence: int,
    ) -> None:
        self.lifecycle_state = lifecycle_state
        self.blocking_issue = blocking_issue
        self.last_event_id = last_event_id
        self.last_sequence = last_sequence


class WorkspaceStore(Protocol):
    def append_event(self, record: JsonObject) -> None: ...

    def rebuild_state(self, session_id: str) -> SessionState: ...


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
    review: ReviewResult | None = None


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
    def to_domain_event(event: DomainEvent, accepted_review_id: str, review: ReviewResult | None) -> DomainEvent:
        if review is not None and not accepted_review_id.strip():
            raise CommitRejectedError(
                field="accepted_review_id",
                reason="accepted review id is required before commit",
            )
        _validate_logical_event(event)
        if review is None:
            if event.event_type in _DIRECT_COMMIT_EVENT_TYPES and not accepted_review_id.strip():
                return event
            raise CommitRejectedError(
                field="accepted_review_id",
                reason="accepted review evidence is required before commit",
            )
        if review.get("decision") != "accepted":
            raise CommitRejectedError(
                field="accepted_review_id",
                reason="accepted review decision is required before commit",
            )
        review_id = review.get("review_id")
        if not isinstance(review_id, str) or not review_id.strip() or review_id != accepted_review_id:
            raise CommitRejectedError(
                field="accepted_review_id",
                reason="accepted review id does not match review evidence",
            )
        return event


def commit_domain_event(request: CommitRequest) -> SessionState:
    event = _StateCommitAdapter.to_domain_event(
        request.event,
        request.accepted_review_id,
        request.review,
    )
    decision = StateGuard.evaluate(
        _StateGuardCommand(request.command.command_role),
        _StateGuardState(
            request.current_state.lifecycle_state,
            request.current_state.blocking_issue,
            request.current_state.last_event_id,
            request.current_state.last_sequence,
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
        case _ as unreachable:
            assert_never(unreachable)

    forbidden_path = _find_forbidden_payload_key(event.payload, "payload")
    if forbidden_path is not None:
        raise CommitRejectedError(
            field=forbidden_path,
            reason="DomainEvent payload contains a flow-control field",
        )

    record = _runtime_event_record(event)
    request.store.append_event(record)
    return request.store.rebuild_state(event.session_id)


def _runtime_event_record(event: DomainEvent) -> JsonObject:
    occurred_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    payload = dict(event.payload)
    if event.event_type == "answer_submitted":
        payload.setdefault("submitted_at", occurred_at)
    return {
        "schema_version": "domain_event.v1",
        "event_id": event.event_id,
        "event_type": event.event_type,
        "aggregate_type": "session",
        "aggregate_id": event.session_id,
        "session_id": event.session_id,
        "sequence": event.sequence,
        "causation_id": event.event_id,
        "correlation_id": event.event_id,
        "occurred_at": occurred_at,
        "actor": {"type": "runtime", "id": "runtime_core"},
        "payload": payload,
        "source_refs": _source_refs(payload.get("source_refs")),
        "privacy_class": "private",
        "audit_summary": "Runtime committed DomainEvent.",
    }


def _source_refs(value: JsonValue | None) -> list[JsonValue]:
    match value:
        case list() as items:
            return items
        case None | bool() | int() | float() | str() | dict():
            return []
        case _ as unreachable:
            assert_never(unreachable)


def _validate_logical_event(event: DomainEvent) -> None:
    for field, value in (
        ("event_id", event.event_id),
        ("event_type", event.event_type),
        ("session_id", event.session_id),
    ):
        if not value.strip():
            raise CommitRejectedError(field=field, reason="DomainEvent logical field is required")
    if event.sequence < 1:
        raise CommitRejectedError(field="sequence", reason="DomainEvent sequence must be positive")


def _find_forbidden_payload_key(value: JsonValue, path: str) -> str | None:
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = _join_path(path, key)
            if key in _FORBIDDEN_PAYLOAD_FIELDS:
                return child_path
            found = _find_forbidden_payload_key(child, child_path)
            if found is not None:
                return found
        return None
    if isinstance(value, list):
        for index, item in enumerate(value):
            found = _find_forbidden_payload_key(item, f"{path}[{index}]")
            if found is not None:
                return found
    return None


def _join_path(prefix: str, key: str) -> str:
    return f"{prefix}.{key}" if prefix else key


__all__ = (
    "CommitRejectedError",
    "CommitRequest",
    "DomainEvent",
    "JsonObject",
    "JsonValue",
    "SessionCommand",
    "SessionState",
    "WorkspaceStore",
    "commit_domain_event",
)
