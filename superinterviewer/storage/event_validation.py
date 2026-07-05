from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum, unique
from pathlib import Path
from types import NoneType
from typing import Final, NoReturn, TypeAlias, assert_never


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
EventInput: TypeAlias = Mapping[str, JsonValue]

CONTRACTS_DIR: Final = Path(__file__).resolve().parents[1] / "contracts"
EVENT_SCHEMA_PATH: Final = CONTRACTS_DIR / "events.schema.json"
TEXT_FIELDS: Final = (
    "event_id",
    "aggregate_type",
    "aggregate_id",
    "session_id",
    "causation_id",
    "correlation_id",
    "occurred_at",
    "privacy_class",
    "audit_summary",
)


@unique
class EventValidationCategory(StrEnum):
    FIELD_INTEGRITY = "field_integrity"
    EVENT_TYPE_NOT_ALLOWED = "event_type_not_allowed"
    PAYLOAD_MISMATCH = "payload_mismatch"
    DUPLICATE_EVENT_ID = "duplicate_event_id"
    SEQUENCE_NOT_CONTIGUOUS = "sequence_not_contiguous"
    REPORT_ALREADY_GENERATED = "report_already_generated"
    EVENT_STREAM_CORRUPT = "event_stream_corrupt"


@unique
class PayloadKind(StrEnum):
    NON_EMPTY_STRING = "non_empty_string"
    LIST = "list"


@dataclass(frozen=True, slots=True)
class ValidatedEvent:
    event_type: str
    session_id: str


@dataclass(frozen=True, slots=True)
class InvalidDomainEventError(Exception):
    category: EventValidationCategory
    field: str | None
    reason: str

    def __str__(self) -> str:
        match self.field:
            case str() as field:
                return f"{self.category.value}:{field}:{self.reason}"
            case None:
                return f"{self.category.value}:{self.reason}"
            case unreachable:
                assert_never(unreachable)


@dataclass(frozen=True, slots=True)
class EventSchemaConfigurationError(Exception):
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.field}: {self.reason}"


PAYLOAD_FIELD_KINDS: Final = {
    "session_created": {
        "session_id": PayloadKind.NON_EMPTY_STRING,
        "resume_id": PayloadKind.NON_EMPTY_STRING,
        "job_id": PayloadKind.NON_EMPTY_STRING,
        "persona_id": PayloadKind.NON_EMPTY_STRING,
    },
    "answer_submitted": {
        "answer_id": PayloadKind.NON_EMPTY_STRING,
        "question_id": PayloadKind.NON_EMPTY_STRING,
        "answer_text": PayloadKind.NON_EMPTY_STRING,
    },
    "coverage_plan_generated": {
        "coverage": PayloadKind.LIST,
        "draft_id": PayloadKind.NON_EMPTY_STRING,
        "review_id": PayloadKind.NON_EMPTY_STRING,
    },
    "report_generated": {
        "report_id": PayloadKind.NON_EMPTY_STRING,
        "path": PayloadKind.NON_EMPTY_STRING,
        "draft_id": PayloadKind.NON_EMPTY_STRING,
        "review_id": PayloadKind.NON_EMPTY_STRING,
        "sample_limitations": PayloadKind.LIST,
    },
}


def validate_event_shape(event: EventInput) -> ValidatedEvent:
    missing = [field for field in sorted(REQUIRED_FIELDS) if field not in event]
    if missing:
        _raise(EventValidationCategory.FIELD_INTEGRITY, missing[0], "required field is missing")

    unknown_fields = [field for field in sorted(event) if field not in ALLOWED_TOP_LEVEL_FIELDS]
    if unknown_fields:
        _raise(EventValidationCategory.FIELD_INTEGRITY, unknown_fields[0], "unknown top-level field")

    if event.get("schema_version") != "domain_event.v1":
        _raise(EventValidationCategory.FIELD_INTEGRITY, "schema_version", "must be domain_event.v1")

    for field in TEXT_FIELDS:
        _required_text(event, field)

    sequence = event.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 1:
        _raise(EventValidationCategory.FIELD_INTEGRITY, "sequence", "must be an integer greater than 0")

    _validate_actor(event)
    payload = _validate_payload_object(event)
    if _as_sequence(event.get("source_refs")) is None:
        _raise(EventValidationCategory.FIELD_INTEGRITY, "source_refs", "must be a list")

    event_type = _required_text(event, "event_type")
    if event_type not in EVENT_TYPES:
        _raise(EventValidationCategory.EVENT_TYPE_NOT_ALLOWED, "event_type", "is not in events.schema.json enum")
    _validate_payload(event_type, payload)
    session_id = _required_text(event, "session_id")
    _reject_path_segments(session_id)
    return ValidatedEvent(event_type, session_id)


def validate_event_stream_rules(event: EventInput, validated: ValidatedEvent, existing_events: Sequence[JsonObject]) -> None:
    event_id = _required_text(event, "event_id")
    for existing in existing_events:
        if existing_text(existing, "event_id") == event_id:
            _raise(EventValidationCategory.DUPLICATE_EVENT_ID, "event_id", "already exists in session event stream")

    expected_sequence = last_sequence(existing_events) + 1
    if event.get("sequence") != expected_sequence:
        _raise(EventValidationCategory.SEQUENCE_NOT_CONTIGUOUS, "sequence", f"expected {expected_sequence}")

    if validated.event_type == "report_generated":
        for existing in existing_events:
            if existing_text(existing, "event_type") == "report_generated":
                _raise(
                    EventValidationCategory.REPORT_ALREADY_GENERATED,
                    "event_type",
                    "report_generated already exists for this session",
                )


def existing_text(event: JsonObject, field: str) -> str:
    value = _as_string(event.get(field))
    if value is None:
        _raise(EventValidationCategory.EVENT_STREAM_CORRUPT, field, "existing event field is invalid")
    return value


def last_sequence(events: Sequence[JsonObject]) -> int:
    if not events:
        return 0
    sequence = events[-1].get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool):
        _raise(EventValidationCategory.EVENT_STREAM_CORRUPT, "sequence", "existing event sequence is invalid")
    return sequence


def as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict() as data:
            return data
        case _:
            return None


def _validate_actor(event: EventInput) -> None:
    actor = as_object(event.get("actor"))
    if actor is None:
        _raise(EventValidationCategory.FIELD_INTEGRITY, "actor", "must be an object")
    _required_text(actor, "type")
    _required_text(actor, "id")


def _validate_payload_object(event: EventInput) -> JsonObject:
    payload = as_object(event.get("payload"))
    if payload is None:
        _raise(EventValidationCategory.PAYLOAD_MISMATCH, "payload", "must be an object")
    return payload


def _validate_payload(event_type: str, payload: JsonObject) -> None:
    for field in PAYLOAD_REQUIRED_FIELDS[event_type]:
        if field not in payload:
            _raise(EventValidationCategory.PAYLOAD_MISMATCH, f"payload.{field}", "required field is missing")

    for field, kind in PAYLOAD_FIELD_KINDS.get(event_type, {}).items():
        _validate_payload_kind(payload.get(field), f"payload.{field}", kind)


def _validate_payload_kind(value: JsonValue | None, field: str, kind: PayloadKind) -> None:
    match kind:
        case PayloadKind.NON_EMPTY_STRING:
            if not isinstance(value, str) or value == "":
                _raise(EventValidationCategory.PAYLOAD_MISMATCH, field, "must be a non-empty string")
        case PayloadKind.LIST:
            if not isinstance(value, list):
                _raise(EventValidationCategory.PAYLOAD_MISMATCH, field, "must be a list")
        case unreachable:
            assert_never(unreachable)


def _load_event_schema() -> JsonObject:
    with EVENT_SCHEMA_PATH.open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    schema = as_object(loaded)
    if schema is None:
        _schema_error("events.schema.json", "must be a JSON object")
    return schema


def _schema_object(data: JsonObject, field: str) -> JsonObject:
    value = as_object(data.get(field))
    if value is None:
        _schema_error(field, "must be an object")
    return value


def _schema_sequence(data: JsonObject, field: str) -> Sequence[JsonValue]:
    value = _as_sequence(data.get(field))
    if value is None:
        _schema_error(field, "must be a list")
    return value


def _schema_strings(values: Sequence[JsonValue], field: str) -> tuple[str, ...]:
    strings: list[str] = []
    for value in values:
        match value:
            case str() as text:
                strings.append(text)
            case _:
                _schema_error(field, "must contain only strings")
    return tuple(strings)


def _load_event_types(schema: JsonObject) -> frozenset[str]:
    properties = _schema_object(schema, "properties")
    event_type = _schema_object(properties, "event_type")
    return frozenset(_schema_strings(_schema_sequence(event_type, "enum"), "event_type.enum"))


def _load_payload_fields(schema: JsonObject) -> dict[str, tuple[str, ...]]:
    payload_fields = _schema_object(schema, "x-payload-required-fields")
    return {
        event_type: _schema_strings(_schema_sequence(payload_fields, event_type), f"x-payload-required-fields.{event_type}")
        for event_type in payload_fields
    }


def _required_text(event: EventInput, field: str) -> str:
    value = _as_string(event.get(field))
    if value is None or value == "":
        _raise(EventValidationCategory.FIELD_INTEGRITY, field, "must be a non-empty string")
    return value


def _reject_path_segments(session_id: str) -> None:
    if session_id in {".", ".."} or "/" in session_id or "\\" in session_id:
        _raise(EventValidationCategory.FIELD_INTEGRITY, "session_id", "must not contain path separators")


def _as_sequence(value: JsonValue | None) -> Sequence[JsonValue] | None:
    match value:
        case list() as items:
            return items
        case _:
            return None


def _as_string(value: JsonValue | None) -> str | None:
    match value:
        case str() as text:
            return text
        case _:
            return None


def _raise(category: EventValidationCategory, field: str | None, reason: str) -> NoReturn:
    raise InvalidDomainEventError(category, field, reason)


def _schema_error(field: str, reason: str) -> NoReturn:
    raise EventSchemaConfigurationError(field, reason)


EVENT_SCHEMA: Final = _load_event_schema()
REQUIRED_FIELDS: Final = frozenset(_schema_strings(_schema_sequence(EVENT_SCHEMA, "required"), "required"))
ALLOWED_TOP_LEVEL_FIELDS: Final = frozenset(_schema_object(EVENT_SCHEMA, "properties"))
EVENT_TYPES: Final = _load_event_types(EVENT_SCHEMA)
PAYLOAD_REQUIRED_FIELDS: Final = _load_payload_fields(EVENT_SCHEMA)


__all__ = (
    "EventInput",
    "EventSchemaConfigurationError",
    "EventValidationCategory",
    "InvalidDomainEventError",
    "JsonObject",
    "JsonValue",
    "ValidatedEvent",
    "as_object",
    "validate_event_shape",
    "validate_event_stream_rules",
)
