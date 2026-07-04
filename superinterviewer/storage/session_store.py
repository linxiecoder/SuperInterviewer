from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from superinterviewer.storage.event_validation import (
    EventInput,
    EventValidationCategory,
    InvalidDomainEventError,
    JsonObject,
    as_object,
    validate_event_shape,
    validate_event_stream_rules,
)


@dataclass(frozen=True, slots=True)
class SessionNotFoundError(Exception):
    session_id: str
    path: Path

    def __str__(self) -> str:
        return f"session {self.session_id} has no events.jsonl at {self.path}"


class SessionStore:
    def __init__(self, workspace_root: str | Path) -> None:
        self._workspace_root = Path(workspace_root)

    def append_event(self, event: EventInput) -> None:
        validated = validate_event_shape(event)
        existing_events = read_events_for_session(self._workspace_root, validated.session_id, require_existing=False)
        validate_event_stream_rules(event, validated, existing_events)
        line = json.dumps(dict(event), ensure_ascii=False, separators=(",", ":")) + "\n"

        path = events_path_for_session(self._workspace_root, validated.session_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="") as handle:
            handle.write(line)

    def _events_path(self, session_id: str) -> Path:
        return events_path_for_session(self._workspace_root, session_id)

    def _read_events(self, session_id: str) -> list[JsonObject]:
        return read_events_for_session(self._workspace_root, session_id, require_existing=False)


def events_path_for_session(workspace_root: str | Path, session_id: str) -> Path:
    _reject_session_path_segments(session_id)
    return Path(workspace_root) / "sessions" / session_id / "events.jsonl"


def state_path_for_session(workspace_root: str | Path, session_id: str) -> Path:
    _reject_session_path_segments(session_id)
    return Path(workspace_root) / "sessions" / session_id / "state.json"


def read_events_for_session(workspace_root: str | Path, session_id: str, *, require_existing: bool = True) -> list[JsonObject]:
    path = events_path_for_session(workspace_root, session_id)
    if not path.exists():
        if require_existing:
            raise SessionNotFoundError(session_id, path)
        return []

    events: list[JsonObject] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.rstrip("\r\n") == "":
                raise InvalidDomainEventError(
                    EventValidationCategory.EVENT_STREAM_CORRUPT,
                    f"events.jsonl:{line_number}",
                    "blank line is not a DomainEvent",
                )
            try:
                parsed = json.loads(line)
            except json.JSONDecodeError as error:
                raise InvalidDomainEventError(
                    EventValidationCategory.EVENT_STREAM_CORRUPT,
                    f"events.jsonl:{line_number}",
                    "line is not valid JSON",
                ) from error
            data = as_object(parsed)
            if data is None:
                raise InvalidDomainEventError(
                    EventValidationCategory.EVENT_STREAM_CORRUPT,
                    f"events.jsonl:{line_number}",
                    "line is not a JSON object",
                )
            events.append(data)
    return events


def _reject_session_path_segments(session_id: str) -> None:
    if session_id in {".", ".."} or "/" in session_id or "\\" in session_id:
        raise InvalidDomainEventError(
            EventValidationCategory.FIELD_INTEGRITY,
            "session_id",
            "must not contain path separators",
        )


__all__ = (
    "EventInput",
    "InvalidDomainEventError",
    "JsonObject",
    "SessionNotFoundError",
    "SessionStore",
    "events_path_for_session",
    "read_events_for_session",
    "state_path_for_session",
)
