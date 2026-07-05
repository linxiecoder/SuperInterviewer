from __future__ import annotations

import json
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias

from superinterviewer.contracts.review_result_validate import validate_review_result as validate_review_result_contract
from superinterviewer.contracts.tool_validate import (
    validate_source_ref,
    validate_tool_result as validate_tool_result_contract,
)


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

CONTRACTS_DIR: Final = Path(__file__).resolve().parents[1] / "contracts"
AGENT_DRAFT_SCHEMA_PATH: Final = CONTRACTS_DIR / "agent_draft.schema.json"
COMMON_TYPES_SCHEMA_PATH: Final = CONTRACTS_DIR / "common_types.schema.json"

HIDDEN_CHAIN_KEYS: Final = {
    "chain_of_thought",
    "chain-of-thought",
    "hidden_chain_of_thought",
    "internal_reasoning",
    "reasoning_trace",
    "thought_process",
    "思维链",
    "内部推理",
}
HIDDEN_CHAIN_TEXT_MARKERS: Final = (
    "chain-of-thought",
    "chain_of_thought",
    "hidden chain-of-thought",
    "思维链",
    "内部推理",
)
DISALLOWED_AGENT_OUTPUT_TYPES: Final = frozenset({"tool_result"})


@dataclass(frozen=True, slots=True)
class ValidationResult:
    valid: bool
    reason: str | None = None
    violated_field: str | None = None


class RuntimeValidationGate:
    def validate_agent_draft(self, draft: JsonValue) -> ValidationResult:
        return validate_agent_draft(draft)

    def validate_tool_result(self, result: JsonValue, *, source_refs_required: bool = True) -> ValidationResult:
        return validate_tool_result(result, source_refs_required=source_refs_required)

    def validate_review_result(self, result: JsonValue) -> ValidationResult:
        return validate_review_result(result)


def validate_agent_draft(draft: JsonValue) -> ValidationResult:
    data = _as_object(draft)
    if data is None:
        return _invalid("AgentDraft must be an object", "AgentDraft")

    schema = AGENT_DRAFT_SCHEMA
    common_types = COMMON_TYPES_SCHEMA
    forbidden_field = _find_forbidden_key(data, _string_set(schema.get("x-forbidden-fields")), "")
    if forbidden_field is not None:
        return _invalid(f"{forbidden_field} is forbidden", forbidden_field)

    hidden_field = _find_hidden_chain_marker(data, "")
    if hidden_field is not None:
        return _invalid("hidden chain-of-thought marker is forbidden", hidden_field)

    required_result = _validate_required(data, _string_set(schema.get("required")))
    if required_result is not None:
        return required_result

    if data.get("schema_version") != "agent_draft.v1":
        return _invalid("schema_version must be agent_draft.v1", "schema_version")

    output_type = _as_string(data.get("output_type"))
    if output_type in DISALLOWED_AGENT_OUTPUT_TYPES:
        return _invalid(f"{output_type} is reserved for ToolResult validation", "output_type")

    for field in ["agent_id", "output_type"]:
        allowed_values = _schema_property_enum(schema, field)
        value = _as_string(data.get(field))
        if value is None or value not in allowed_values:
            return _invalid(f"{field} is not allowed", field)

    confidence = _as_string(data.get("confidence"))
    if confidence is None or confidence not in _common_type_enum(common_types, "Confidence"):
        return _invalid("confidence is not allowed", "confidence")

    if _as_object(data.get("content")) is None:
        return _invalid("content must be an object", "content")

    source_refs = _as_sequence(data.get("source_refs"))
    if source_refs is None:
        return _invalid("source_refs must be a list", "source_refs")
    if len(source_refs) == 0:
        return _invalid("source_refs must not be empty", "source_refs")
    for index, source_ref in enumerate(source_refs):
        result = _result_from_errors(validate_source_ref(source_ref, f"source_refs[{index}]"))
        if not result.valid:
            return result

    warnings = _as_sequence(data.get("warnings"))
    if warnings is None:
        return _invalid("warnings must be a list", "warnings")
    for index, warning in enumerate(warnings):
        if _as_string(warning) is None:
            return _invalid(f"warnings[{index}] must be a string", f"warnings[{index}]")

    if _as_string(data.get("audit_summary")) is None:
        return _invalid("audit_summary must be a string", "audit_summary")
    if _as_string(data.get("created_at")) is None:
        return _invalid("created_at must be a string", "created_at")
    return ValidationResult(valid=True)


def validate_tool_result(result: JsonValue, *, source_refs_required: bool = True) -> ValidationResult:
    data = _as_object(result)
    if data is None:
        return _invalid("ToolResult must be an object", "ToolResult")

    contract_result = _result_from_errors(validate_tool_result_contract(result))
    if not contract_result.valid:
        return contract_result

    source_refs = _as_sequence(data.get("source_refs"))
    if data.get("status") == "ok" and source_refs_required and source_refs is not None and len(source_refs) == 0:
        return _invalid("source_refs must not be empty when status is ok", "source_refs")
    return ValidationResult(valid=True)


def validate_review_result(result: JsonValue) -> ValidationResult:
    data = _as_object(result)
    if data is None:
        return _invalid("ReviewResult must be an object", "ReviewResult")

    contract_result = _result_from_errors(validate_review_result_contract(result))
    if not contract_result.valid:
        return contract_result

    policy_checks = _as_object(data.get("policy_checks"))
    if data.get("decision") == "accepted" and policy_checks is not None and policy_checks.get("state_valid") is False:
        return _invalid("accepted ReviewResult requires policy_checks.state_valid=true", "policy_checks.state_valid")
    return ValidationResult(valid=True)


def _load_schema(path: Path) -> JsonObject:
    with path.open("r", encoding="utf-8") as handle:
        payload: JsonValue = json.load(handle)
    data = _as_object(payload)
    if data is None:
        return {}
    return data


def _as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict() as data:
            return data
        case _:
            return None


AGENT_DRAFT_SCHEMA: Final = _load_schema(AGENT_DRAFT_SCHEMA_PATH)
COMMON_TYPES_SCHEMA: Final = _load_schema(COMMON_TYPES_SCHEMA_PATH)


def _as_sequence(value: JsonValue) -> Sequence[JsonValue] | None:
    match value:
        case list() as items:
            return items
        case _:
            return None


def _as_string(value: JsonValue) -> str | None:
    match value:
        case str() as text:
            return text
        case _:
            return None


def _string_set(value: JsonValue) -> frozenset[str]:
    items = _as_sequence(value)
    if items is None:
        return frozenset()
    values: list[str] = []
    for item in items:
        text = _as_string(item)
        if text is not None:
            values.append(text)
    return frozenset(values)


def _schema_property_enum(schema: JsonObject, field: str) -> frozenset[str]:
    properties = _as_object(schema.get("properties"))
    if properties is None:
        return frozenset()
    field_schema = _as_object(properties.get(field))
    if field_schema is None:
        return frozenset()
    return _string_set(field_schema.get("enum"))


def _common_type_enum(schema: JsonObject, type_name: str) -> frozenset[str]:
    defs = _as_object(schema.get("$defs"))
    if defs is None:
        return frozenset()
    type_schema = _as_object(defs.get(type_name))
    if type_schema is None:
        return frozenset()
    return _string_set(type_schema.get("enum"))


def _validate_required(data: JsonObject, required_fields: Collection[str]) -> ValidationResult | None:
    for field in sorted(required_fields):
        if field not in data:
            return _invalid(f"{field} is required", field)
    return None


def _find_forbidden_key(value: JsonValue, forbidden_fields: Collection[str], prefix: str) -> str | None:
    match value:
        case dict() as data:
            for key, child in data.items():
                path = _join_path(prefix, key)
                if key in forbidden_fields:
                    return path
                found = _find_forbidden_key(child, forbidden_fields, path)
                if found is not None:
                    return found
            return None
        case list() as items:
            for index, item in enumerate(items):
                found = _find_forbidden_key(item, forbidden_fields, f"{prefix}[{index}]")
                if found is not None:
                    return found
            return None
        case _:
            return None


def _find_hidden_chain_marker(value: JsonValue, prefix: str) -> str | None:
    match value:
        case dict() as data:
            for key, child in data.items():
                path = _join_path(prefix, key)
                if key in HIDDEN_CHAIN_KEYS:
                    return path
                found = _find_hidden_chain_marker(child, path)
                if found is not None:
                    return found
            return None
        case list() as items:
            for index, item in enumerate(items):
                found = _find_hidden_chain_marker(item, f"{prefix}[{index}]")
                if found is not None:
                    return found
            return None
        case str() as text:
            lowered = text.strip().lower()
            for marker in HIDDEN_CHAIN_TEXT_MARKERS:
                if _text_contains_hidden_chain_marker(lowered, marker):
                    return prefix
            return None
        case _:
            return None


def _text_contains_hidden_chain_marker(text: str, marker: str) -> bool:
    if marker in {"思维链", "内部推理"}:
        return f"{marker}:" in text or f"{marker}：" in text
    return marker in text


def _join_path(prefix: str, key: str) -> str:
    if prefix == "":
        return key
    return f"{prefix}.{key}"


def _result_from_errors(errors: Sequence[str]) -> ValidationResult:
    if len(errors) == 0:
        return ValidationResult(valid=True)
    reason = errors[0]
    return _invalid(reason, _field_from_error(reason))


def _field_from_error(error: str) -> str:
    for separator in [" is ", " must ", " contains "]:
        if separator in error:
            return error.split(separator, maxsplit=1)[0]
    return error


def _invalid(reason: str, violated_field: str) -> ValidationResult:
    return ValidationResult(valid=False, reason=reason, violated_field=violated_field)
