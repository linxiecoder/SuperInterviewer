from __future__ import annotations

from collections.abc import Collection, Sequence
from types import NoneType
from typing import Final, TypeAlias


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

PRIVACY_CLASSES: Final = {"public", "private", "sensitive"}
SOURCE_TYPES: Final = {"resume", "job", "session", "question", "answer", "feedback", "report", "story_card", "tool_result"}
OPERATIONS: Final = {"read", "write"}
TOOL_RESULT_STATUSES: Final = {"ok", "denied", "error"}
TOOL_RESULT_FORBIDDEN_FIELDS: Final = {"event_type", "state_change", "DomainEvent"}
TOOL_REQUEST_FIELDS: Final = set("schema_version request_id task_id caller tool_name operation scope privacy_class arguments source_refs_required created_at".split())
TOOL_SCOPE_FIELDS: Final = {"scope_type", "session_id", "resource_ids"}
TOOL_RESULT_FIELDS: Final = set("schema_version result_id request_id tool_name status data source_refs warnings error privacy_summary created_at".split())
TOOL_SPEC_FIELDS: Final = set("tool_name version operations input_schema output_schema allowed_callers allowed_scopes privacy_class source_refs_required is_remote enabled write_capability".split())


def as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict() as data:
            return data
        case _:
            return None


def as_sequence(value: JsonValue) -> Sequence[JsonValue] | None:
    match value:
        case list() as items:
            return items
        case _:
            return None


def as_string(value: JsonValue) -> str | None:
    match value:
        case str() as text:
            return text
        case _:
            return None


def missing_field_errors(data: JsonObject, fields: Collection[str], prefix: str) -> list[str]:
    return [f"{prefix}.{field} is required" if prefix else f"{field} is required" for field in sorted(fields) if field not in data]


def require_non_empty_string(data: JsonObject, field: str) -> list[str]:
    text = as_string(data.get(field))
    if text is None or text == "":
        return [f"{field} must be a non-empty string"]
    return []


def validate_string_sequence(value: JsonValue, label: str) -> list[str]:
    items = as_sequence(value)
    if items is None:
        return [f"{label} must be a list"]
    errors: list[str] = []
    for index, item in enumerate(items):
        if as_string(item) is None:
            errors.append(f"{label}[{index}] must be a string")
    return errors


def validate_source_ref(value: JsonValue, label: str) -> list[str]:
    data = as_object(value)
    if data is None:
        return [f"{label} must be an object"]
    errors = missing_field_errors(data, {"source_type", "source_id", "path", "span", "summary"}, label)
    if data.get("source_type") not in SOURCE_TYPES:
        errors.append(f"{label}.source_type is not allowed")
    for field in ["source_id", "path", "summary"]:
        errors.extend(require_non_empty_string(data, f"{field}"))
    span = as_object(data.get("span"))
    if span is None:
        errors.append(f"{label}.span must be an object")
    else:
        for field in ["start", "end"]:
            if not isinstance(span.get(field), int):
                errors.append(f"{label}.span.{field} must be an integer")
    return errors


def validate_tool_request(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["ToolRequest must be an object"]
    errors = missing_field_errors(data, TOOL_REQUEST_FIELDS, "")
    for field in ["request_id", "task_id", "tool_name", "created_at"]:
        errors.extend(require_non_empty_string(data, field))
    if data.get("schema_version") != "tool_request.v1":
        errors.append("schema_version must be tool_request.v1")
    if data.get("caller") != "runtime":
        errors.append("caller must be runtime")
    if data.get("operation") not in OPERATIONS:
        errors.append("operation is not allowed")
    if data.get("privacy_class") not in PRIVACY_CLASSES:
        errors.append("privacy_class is not allowed")
    if not isinstance(data.get("source_refs_required"), bool):
        errors.append("source_refs_required must be boolean")
    if as_object(data.get("arguments")) is None:
        errors.append("arguments must be an object")
    scope = as_object(data.get("scope"))
    if scope is None:
        errors.append("scope must be an object")
    else:
        errors.extend(missing_field_errors(scope, TOOL_SCOPE_FIELDS, "scope"))
        scope_type = as_string(scope.get("scope_type"))
        if scope_type is None or scope_type == "":
            errors.append("scope.scope_type must be a non-empty string")
        errors.extend(validate_string_sequence(scope.get("resource_ids"), "scope.resource_ids"))
    return errors


def validate_tool_result(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["ToolResult must be an object"]
    errors = missing_field_errors(data, TOOL_RESULT_FIELDS, "")
    for field in ["result_id", "request_id", "tool_name", "privacy_summary", "created_at"]:
        errors.extend(require_non_empty_string(data, field))
    if data.get("schema_version") != "tool_result.v1":
        errors.append("schema_version must be tool_result.v1")
    if data.get("status") not in TOOL_RESULT_STATUSES:
        errors.append("status is not allowed")
    for field in sorted(TOOL_RESULT_FORBIDDEN_FIELDS):
        if field in data:
            errors.append(f"{field} is forbidden")
    if as_object(data.get("data")) is None:
        errors.append("data must be an object")
    errors.extend(validate_string_sequence(data.get("warnings"), "warnings"))
    source_refs = as_sequence(data.get("source_refs"))
    if source_refs is None:
        errors.append("source_refs must be a list")
    else:
        for index, source_ref in enumerate(source_refs):
            errors.extend(validate_source_ref(source_ref, f"source_refs[{index}]"))
    return errors


def validate_tool_spec(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["ToolSpec must be an object"]
    errors = missing_field_errors(data, TOOL_SPEC_FIELDS, "")
    for field in ["tool_name", "version"]:
        errors.extend(require_non_empty_string(data, field))
    if data.get("privacy_class") not in PRIVACY_CLASSES:
        errors.append("privacy_class is not allowed")
    for field in ["source_refs_required", "is_remote", "enabled", "write_capability"]:
        if not isinstance(data.get(field), bool):
            errors.append(f"{field} must be boolean")
    for field in ["input_schema", "output_schema"]:
        if as_object(data.get(field)) is None:
            errors.append(f"{field} must be an object")
    errors.extend(validate_string_sequence(data.get("allowed_scopes"), "allowed_scopes"))
    operations = as_sequence(data.get("operations"))
    if operations is None:
        errors.append("operations must be a list")
    else:
        for operation in operations:
            if operation not in OPERATIONS:
                errors.append("operations contains unsupported operation")
    allowed_callers = as_sequence(data.get("allowed_callers"))
    if allowed_callers is None:
        errors.append("allowed_callers must be a list")
    elif "runtime" not in allowed_callers:
        errors.append("allowed_callers must include runtime")
    return errors
