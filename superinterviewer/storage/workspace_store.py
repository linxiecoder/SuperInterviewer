from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol, assert_never

from superinterviewer.storage.event_validation import JsonObject, JsonValue
from superinterviewer.storage.session_store import SessionStore, read_events_for_session, state_path_for_session
from superinterviewer.storage.state_rebuilder import SessionStateSnapshot, rebuild_session_state


class DomainEventInput(Protocol):
    @property
    def event_id(self) -> str: ...

    @property
    def event_type(self) -> str: ...

    @property
    def session_id(self) -> str: ...

    @property
    def sequence(self) -> int: ...

    @property
    def payload(self) -> JsonObject: ...


class WorkspaceStore:
    def __init__(self, workspace_root: str | Path) -> None:
        self._workspace_root = Path(workspace_root)
        self._session_store = SessionStore(self._workspace_root)

    def append_event(self, event: DomainEventInput) -> None:
        self._session_store.append_event(_runtime_event_record(event))

    def rebuild_state(self, session_id: str) -> SessionStateSnapshot:
        snapshot = rebuild_session_state(read_events_for_session(self._workspace_root, session_id))
        path = state_path_for_session(self._workspace_root, session_id)
        path.write_text(
            json.dumps(snapshot.to_dict(), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        return snapshot


def _runtime_event_record(event: DomainEventInput) -> JsonObject:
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
        "occurred_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "actor": {"type": "runtime", "id": "runtime_core"},
        "payload": event.payload,
        "source_refs": _source_refs(event.payload.get("source_refs")),
        "privacy_class": "private",
        "audit_summary": "Runtime committed DomainEvent.",
    }


def _source_refs(value: JsonValue | None) -> list[JsonValue]:
    match value:
        case list() as items:
            return items
        case None | bool() | int() | float() | str() | dict():
            return []
        case unreachable:
            assert_never(unreachable)


__all__ = ("WorkspaceStore",)
