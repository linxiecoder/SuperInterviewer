from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import NoReturn, Sequence, assert_never

from superinterviewer.storage.event_validation import (
    EventValidationCategory,
    InvalidDomainEventError,
    JsonObject,
    JsonValue,
    validate_event_shape,
)


@dataclass(frozen=True, slots=True)
class StateReplayError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


class SessionStateSnapshot:
    def __init__(self, data: JsonObject) -> None:
        self._data = data

    @property
    def lifecycle_state(self) -> str:
        return _text(self._data, "lifecycle_state")

    @property
    def blocking_issue(self) -> str | None:
        return _optional_text(self._data, "blocking_issue")

    @property
    def last_event_id(self) -> str | None:
        return _optional_text(self._data, "last_event_id")

    @property
    def last_sequence(self) -> int:
        return _int(self._data, "last_sequence")

    def to_dict(self) -> JsonObject:
        return deepcopy(self._data)


def rebuild_session_state(events: Sequence[JsonObject]) -> SessionStateSnapshot:
    validated = _validated_events(events)
    if not validated:
        raise StateReplayError("events", "event stream must contain at least one DomainEvent")

    ordered = sorted(validated, key=_sequence)
    session_id = _text(ordered[0], "session_id")
    state = _initial_state(session_id)
    for event in ordered:
        if _text(event, "session_id") != session_id:
            raise StateReplayError("session_id", "event stream contains multiple sessions")
        _apply_event(state, event)

    last_event = ordered[-1]
    state["last_event_id"] = _text(last_event, "event_id")
    state["last_sequence"] = _sequence(last_event)
    state["updated_at"] = _text(last_event, "occurred_at")
    return SessionStateSnapshot(state)


def _validated_events(events: Sequence[JsonObject]) -> list[JsonObject]:
    validated: list[JsonObject] = []
    for line_number, event in enumerate(events, start=1):
        try:
            validate_event_shape(event)
        except InvalidDomainEventError as error:
            raise InvalidDomainEventError(
                EventValidationCategory.EVENT_STREAM_CORRUPT,
                _line_field(line_number, error.field),
                error.reason,
            ) from error
        validated.append(event)
    return validated


def _line_field(line_number: int, field: str | None) -> str:
    match field:
        case str() as name:
            return f"events.jsonl:{line_number}:{name}"
        case None:
            return f"events.jsonl:{line_number}"
        case unreachable:
            assert_never(unreachable)


def _initial_state(session_id: str) -> JsonObject:
    return {
        "schema_version": "session_state.v1",
        "session_id": session_id,
        "lifecycle_state": "in_progress",
        "blocking_issue": None,
        "resume_id": "",
        "job_id": "",
        "persona_id": "",
        "current_question_id": None,
        "coverage": [],
        "question_order": [],
        "answer_status": {"last_answer_id": None, "pending_feedback_answer_id": None, "answer_records": []},
        "next_actions": [],
        "conflict_resolution": None,
        "report": {"status": "not_requested", "path": None, "generated_event_id": None},
        "story_deposit": {"candidate_count": 0, "unreviewed_card_count": 0},
        "last_event_id": "",
        "last_sequence": 0,
        "updated_at": "",
    }


def _apply_event(state: JsonObject, event: JsonObject) -> None:
    payload = _object(event, "payload")
    event_type = _text(event, "event_type")
    match event_type:
        case "resume_registered":
            state["resume_id"] = _text(payload, "resume_id")
        case "job_registered":
            state["job_id"] = _text(payload, "job_id")
        case "session_created":
            state["session_id"] = _text(payload, "session_id")
            state["resume_id"] = _text(payload, "resume_id")
            state["job_id"] = _text(payload, "job_id")
            state["persona_id"] = _text(payload, "persona_id")
            initial_coverage = payload.get("initial_coverage")
            if isinstance(initial_coverage, list):
                state["coverage"] = initial_coverage
            state["lifecycle_state"] = "in_progress"
        case "coverage_plan_generated":
            state["coverage"] = _array(payload, "coverage")
        case "question_created":
            question_id = _text(payload, "question_id")
            state["current_question_id"] = question_id
            _array(state, "question_order").append(question_id)
        case "answer_submitted":
            answer_id = _text(payload, "answer_id")
            question_id = _text(payload, "question_id")
            submitted_at = _optional_text(payload, "submitted_at") or _text(event, "occurred_at")
            state["current_question_id"] = question_id
            answer_status = _object(state, "answer_status")
            answer_status["last_answer_id"] = answer_id
            answer_status["pending_feedback_answer_id"] = answer_id
            _array(answer_status, "answer_records").append(
                {
                    "answer_id": answer_id,
                    "question_id": question_id,
                    "answer_text": _text(payload, "answer_text"),
                    "submitted_at": submitted_at,
                }
            )
        case "feedback_generated":
            _object(state, "answer_status")["pending_feedback_answer_id"] = None
            state["next_actions"] = _array(payload, "next_actions")
            _apply_coverage_updates(state, _optional_array(payload, "coverage_updates"))
        case "conflict_detected":
            state["blocking_issue"] = "fact_conflict"
            state["conflict_resolution"] = {
                "conflict_id": _text(payload, "conflict_id"),
                "evidence": _array(payload, "evidence"),
                "options": _array(payload, "options"),
                "impact_summary": _text(payload, "impact_summary"),
            }
        case "conflict_resolved":
            state["blocking_issue"] = None
            state["conflict_resolution"] = None
        case "next_actions_generated":
            state["next_actions"] = _array(payload, "next_actions")
        case "session_ended":
            state["lifecycle_state"] = "pending_report"
            _object(state, "report")["status"] = "pending"
        case "report_generated":
            state["lifecycle_state"] = "completed"
            state["blocking_issue"] = None
            report = _object(state, "report")
            report["status"] = "generated"
            report["path"] = _text(payload, "path")
            report["generated_event_id"] = _text(event, "event_id")
        case "story_candidate_added":
            story_deposit = _object(state, "story_deposit")
            story_deposit["candidate_count"] = _int(story_deposit, "candidate_count") + 1
        case "story_card_upserted":
            if _bool(payload, "unreviewed"):
                story_deposit = _object(state, "story_deposit")
                story_deposit["unreviewed_card_count"] = _int(story_deposit, "unreviewed_card_count") + 1
        case "story_card_confirmed":
            story_deposit = _object(state, "story_deposit")
            story_deposit["unreviewed_card_count"] = max(0, _int(story_deposit, "unreviewed_card_count") - 1)
        case "runtime_error_recorded":
            return
        case unreachable:
            _state_error("event_type", f"unsupported event type: {event_type}")
            assert_never(unreachable)


def _object(data: JsonObject, field: str) -> JsonObject:
    value = data.get(field)
    match value:
        case dict() as child:
            return child
        case unreachable:
            _state_error(field, "must be an object")
            assert_never(unreachable)


def _array(data: JsonObject, field: str) -> list[JsonValue]:
    value = data.get(field)
    match value:
        case list() as items:
            return items
        case unreachable:
            _state_error(field, "must be a list")
            assert_never(unreachable)


def _optional_array(data: JsonObject, field: str) -> list[JsonValue]:
    value = data.get(field)
    if value is None:
        return []
    match value:
        case list() as items:
            return items
        case unreachable:
            _state_error(field, "must be a list")
            assert_never(unreachable)


def _apply_coverage_updates(state: JsonObject, updates: list[JsonValue]) -> None:
    if not updates:
        return
    coverage = _array(state, "coverage")
    for update in updates:
        if not isinstance(update, dict):
            continue
        coverage_id = update.get("coverage_id")
        if not isinstance(coverage_id, str) or not coverage_id:
            continue
        for item in coverage:
            if isinstance(item, dict) and item.get("coverage_id") == coverage_id:
                _apply_coverage_update(item, update)
                break


def _apply_coverage_update(item: JsonObject, update: JsonObject) -> None:
    status = update.get("status")
    if isinstance(status, str) and status in {"new", "in_progress", "covered", "weak"}:
        item["status"] = status
    evidence_refs = update.get("evidence_refs")
    if isinstance(evidence_refs, list):
        item["evidence_refs"] = evidence_refs


def _text(data: JsonObject, field: str) -> str:
    value = data.get(field)
    match value:
        case str() as text if text != "":
            return text
        case unreachable:
            _state_error(field, "must be a non-empty string")
            assert_never(unreachable)


def _optional_text(data: JsonObject, field: str) -> str | None:
    value = data.get(field)
    match value:
        case str() as text:
            return text
        case None:
            return None
        case unreachable:
            _state_error(field, "must be a string or null")
            assert_never(unreachable)


def _int(data: JsonObject, field: str) -> int:
    value = data.get(field)
    if not isinstance(value, int) or isinstance(value, bool):
        raise StateReplayError(field, "must be an integer")
    return value


def _sequence(event: JsonObject) -> int:
    return _int(event, "sequence")


def _bool(data: JsonObject, field: str) -> bool:
    value = data.get(field)
    if not isinstance(value, bool):
        raise StateReplayError(field, "must be a boolean")
    return value


def _state_error(field: str, reason: str) -> NoReturn:
    raise StateReplayError(field, reason)


__all__ = (
    "SessionStateSnapshot",
    "StateReplayError",
    "rebuild_session_state",
)
