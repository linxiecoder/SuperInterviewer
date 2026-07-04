from __future__ import annotations

from collections.abc import Collection, Sequence
from types import NoneType
from typing import Final, TypeAlias


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

SKILL_CONTRACT_IDS: Final = (
    "coverage_plan_v1",
    "question_generation_v1",
    "backend_feedback_v1",
    "fact_conflict_v1",
    "report_generation_v1",
    "story_card_v1",
    "review_contract_v1",
)
SKILL_CONTRACT_FIELDS: Final = set(
    "skill_id version task_type input_schema output_schema prompt_template allowed_agents tool_policy privacy_policy reviewer_requirement source_ref_policy blocking_conditions".split()
)
SKILL_INPUT_FIELDS: Final = {"agent_task", "context_pack", "required_source_refs", "privacy_scope"}
SKILL_OUTPUT_FIELDS: Final = {"output_type", "content_schema"}
TOOL_POLICY_FIELDS: Final = {
    "state_guard_required",
    "allow_write_operations",
    "read_write_separation",
    "source_refs_required",
    "redact_sensitive_logs",
    "remote_mcp_enabled",
    "treat_tool_output_as_untrusted",
}
PRIVACY_POLICY_FIELDS: Final = {
    "store_hidden_chain_of_thought",
    "redact_sensitive_text",
    "audit_summary_allowed_fields",
    "remote_mcp_enabled",
}
SOURCE_REF_POLICY_FIELDS: Final = {
    "agent_generated_content_requires_source_refs",
    "raw_input_events_exempt",
    "requirements_by_output_type",
}
REVIEWER_OUTPUT_TYPES: Final = ("question", "feedback", "conflict", "next_actions", "report", "story_card", "tool_result")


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


def validate_required_object(data: JsonObject, field: str, required_fields: Collection[str]) -> list[str]:
    nested = as_object(data.get(field))
    if nested is None:
        return [f"{field} must be an object"]
    return missing_field_errors(nested, required_fields, field)


def validate_bool_policy(data: JsonObject, field: str, required_fields: Collection[str]) -> list[str]:
    nested = as_object(data.get(field))
    if nested is None:
        return [f"{field} must be an object"]
    errors = missing_field_errors(nested, required_fields, field)
    for item in sorted(required_fields):
        if item != "audit_summary_allowed_fields" and not isinstance(nested.get(item), bool):
            errors.append(f"{field}.{item} must be boolean")
    return errors


def validate_reviewer_requirement(value: JsonValue) -> list[str]:
    rows = as_sequence(value)
    if rows is None:
        return ["reviewer_requirement is required"]
    output_types: list[str | None] = []
    for row in rows:
        data = as_object(row)
        if data is None:
            return ["reviewer_requirement rows must be objects"]
        output_types.append(as_string(data.get("output_type")))
    if tuple(output_types) != REVIEWER_OUTPUT_TYPES:
        return ["reviewer_requirement must cover the reviewer output type table"]
    return []


def validate_skill_contract(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["SkillContract must be an object"]
    errors = missing_field_errors(data, SKILL_CONTRACT_FIELDS, "")
    if data.get("skill_id") not in SKILL_CONTRACT_IDS:
        errors.append("skill_id is not a built-in SkillContract")
    if data.get("version") != "skill_contract.v1":
        errors.append("version must be skill_contract.v1")
    errors.extend(require_non_empty_string(data, "prompt_template"))
    errors.extend(validate_string_sequence(data.get("allowed_agents"), "allowed_agents"))
    errors.extend(validate_string_sequence(data.get("blocking_conditions"), "blocking_conditions"))
    errors.extend(validate_required_object(data, "input_schema", SKILL_INPUT_FIELDS))
    errors.extend(validate_required_object(data, "output_schema", SKILL_OUTPUT_FIELDS))
    errors.extend(validate_bool_policy(data, "tool_policy", TOOL_POLICY_FIELDS))
    errors.extend(validate_bool_policy(data, "privacy_policy", PRIVACY_POLICY_FIELDS))
    errors.extend(validate_required_object(data, "source_ref_policy", SOURCE_REF_POLICY_FIELDS))
    if "reviewer_requirement" in data:
        errors.extend(validate_reviewer_requirement(data["reviewer_requirement"]))
    return errors
