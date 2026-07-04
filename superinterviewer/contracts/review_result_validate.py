from __future__ import annotations

from collections.abc import Collection, Sequence
from types import NoneType
from typing import Final, TypeAlias


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

REVIEW_RESULT_DECISIONS: Final = ("accepted", "retryable_error", "blocking_error")
REVIEW_RESULT_FIELDS: Final = set(
    "schema_version review_id draft_id task_id session_id reviewer_agent_id decision issues required_changes policy_checks accepted_draft_hash audit_summary created_at".split()
)
POLICY_CHECK_FIELDS: Final = {
    "schema_valid",
    "source_refs_valid",
    "privacy_valid",
    "state_valid",
    "domain_scope_valid",
    "no_hidden_chain_of_thought",
}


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
    return [f"{label}[{index}] must be a string" for index, item in enumerate(items) if as_string(item) is None]


def validate_policy_checks(value: JsonValue) -> list[str]:
    policy_checks = as_object(value)
    if policy_checks is None:
        return ["policy_checks must be an object"]
    errors = missing_field_errors(policy_checks, POLICY_CHECK_FIELDS, "policy_checks")
    unknown_fields = sorted(set(policy_checks) - POLICY_CHECK_FIELDS)
    for field in unknown_fields:
        errors.append(f"policy_checks.{field} is not allowed")
    for field in sorted(POLICY_CHECK_FIELDS):
        if field in policy_checks and not isinstance(policy_checks.get(field), bool):
            errors.append(f"policy_checks.{field} must be boolean")
    return errors


def validate_accepted_hash(data: JsonObject) -> list[str]:
    value = data.get("accepted_draft_hash")
    if data.get("decision") == "accepted":
        text = as_string(value)
        if text is None or text == "":
            return ["accepted_draft_hash is required for accepted decision"]
        return []
    if value is not None and as_string(value) is None:
        return ["accepted_draft_hash must be a string or null"]
    return []


def validate_review_result(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["ReviewResult must be an object"]
    errors = missing_field_errors(data, REVIEW_RESULT_FIELDS, "")
    for field in sorted(set(data) - REVIEW_RESULT_FIELDS):
        errors.append(f"{field} is not allowed")
    if data.get("schema_version") != "review_result.v1":
        errors.append("schema_version must be review_result.v1")
    if data.get("decision") not in REVIEW_RESULT_DECISIONS:
        errors.append("decision is not allowed")
    for field in ["review_id", "draft_id", "task_id", "session_id", "reviewer_agent_id", "audit_summary", "created_at"]:
        errors.extend(require_non_empty_string(data, field))
    errors.extend(validate_string_sequence(data.get("issues"), "issues"))
    errors.extend(validate_string_sequence(data.get("required_changes"), "required_changes"))
    errors.extend(validate_policy_checks(data.get("policy_checks")))
    errors.extend(validate_accepted_hash(data))
    return errors
