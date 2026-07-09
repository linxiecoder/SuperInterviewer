from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import assert_never

from superinterviewer.storage.event_validation import JsonObject, JsonValue
from superinterviewer.storage.session_store import read_events_for_session
from superinterviewer.storage.state_rebuilder import rebuild_session_state


@dataclass(frozen=True, slots=True)
class SessionHistoryEntry:
    session_id: str
    title: str
    resume: str
    job: str
    date: str
    created_at: str
    updated_at: str
    status: str
    persona_id: str


class SessionHistoryReader:
    def __init__(self, workspace_root: str | Path) -> None:
        self._workspace_root = Path(workspace_root)

    def list_sessions(self) -> tuple[SessionHistoryEntry, ...]:
        sessions_dir = self._workspace_root / "sessions"
        if not sessions_dir.exists():
            return ()
        entries = [
            _entry_from_events(path.name, read_events_for_session(self._workspace_root, path.name))
            for path in sorted(sessions_dir.iterdir())
            if path.is_dir() and (path / "events.jsonl").exists()
        ]
        return tuple(sorted(entries, key=lambda entry: entry.updated_at, reverse=True))

    def persona_for_session(self, session_id: str) -> str | None:
        for entry in self.list_sessions():
            if entry.session_id == session_id:
                return entry.persona_id
        return None


def _entry_from_events(session_id: str, events: list[JsonObject]) -> SessionHistoryEntry:
    ordered = sorted(events, key=_sequence)
    created = _first_event(ordered, "session_created")
    state = rebuild_session_state(ordered).to_dict()
    resume = _payload_text(created, "resume_title") or _payload_text(created, "resume_id") or _text(state, "resume_id", "")
    job = _payload_text(created, "job_title") or _payload_text(created, "job_id") or _text(state, "job_id", "")
    created_at = _text(created, "occurred_at", "")
    updated_at = _text(ordered[-1], "occurred_at", created_at)
    return SessionHistoryEntry(
        session_id=session_id,
        title=f"{resume} / {job}",
        resume=resume,
        job=job,
        date=created_at[:10],
        created_at=created_at,
        updated_at=updated_at,
        status=_text(state, "lifecycle_state", "in_progress"),
        persona_id=_payload_text(created, "persona_id") or _text(state, "persona_id", "default"),
    )


def _first_event(events: list[JsonObject], event_type: str) -> JsonObject:
    for event in events:
        if event.get("event_type") == event_type:
            return event
    return events[0]


def _payload_text(event: JsonObject, field: str) -> str | None:
    payload = event.get("payload")
    match payload:
        case dict() as data:
            value = data.get(field)
            return value if isinstance(value, str) and value else None
        case None | bool() | int() | float() | str() | list():
            return None
        case unreachable:
            assert_never(unreachable)


def _text(data: JsonObject, field: str, fallback: str) -> str:
    value = data.get(field)
    return value if isinstance(value, str) and value else fallback


def _sequence(event: JsonObject) -> int:
    value = event.get("sequence")
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return 0
