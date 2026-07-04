from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue


@dataclass(frozen=True, slots=True)
class EnforcementResult:
    allowed: bool
    reason: str | None = None
    signal: str | None = None


class AgentTask(Protocol):
    agent_id: str


class SkillContractEnforcer:
    @staticmethod
    def check_allowed_agent(task: AgentTask, contract: JsonObject) -> EnforcementResult:
        if task.agent_id in _string_list(contract.get("allowed_agents")):
            return EnforcementResult(allowed=True)
        return EnforcementResult(allowed=False, reason="agent_not_allowed")

    @staticmethod
    def check_output_schema(draft: JsonObject, contract: JsonObject) -> EnforcementResult:
        output_schema = _as_object(contract.get("output_schema"))
        content_schema = None if output_schema is None else _as_object(output_schema.get("content_schema"))
        if content_schema is not None and _matches_schema(draft.get("content"), content_schema):
            return EnforcementResult(allowed=True)
        return EnforcementResult(allowed=False, reason="output_schema_mismatch", signal="retryable_error")


def _as_object(value: JsonValue | None) -> JsonObject | None:
    match value:
        case dict() as data:
            return data
        case _:
            return None


def _as_list(value: JsonValue | None) -> list[JsonValue] | None:
    match value:
        case list() as items:
            return items
        case _:
            return None


def _string_list(value: JsonValue | None) -> list[str]:
    items = _as_list(value)
    if items is None:
        return []
    strings: list[str] = []
    for item in items:
        match item:
            case str() as text:
                strings.append(text)
            case _:
                return []
    return strings


def _matches_schema(value: JsonValue | None, schema: JsonObject) -> bool:
    schema_type = schema.get("type")
    if schema_type is not None and not _matches_type(value, schema_type):
        return False
    if schema_type == "object":
        data = _as_object(value)
        if data is None:
            return False
        required = _string_list(schema.get("required"))
        if any(field not in data for field in required):
            return False
        properties = _as_object(schema.get("properties"))
        if properties is None:
            return True
        for field, field_schema in properties.items():
            nested_schema = _as_object(field_schema)
            if field in data and nested_schema is not None and not _matches_schema(data[field], nested_schema):
                return False
    if schema_type == "array":
        items = _as_list(value)
        item_schema = _as_object(schema.get("items"))
        if items is None:
            return False
        if item_schema is not None:
            return all(_matches_schema(item, item_schema) for item in items)
    return True


def _matches_type(value: JsonValue | None, schema_type: JsonValue) -> bool:
    match schema_type:
        case str() as single_type:
            return _matches_single_type(value, single_type)
        case list() as options:
            return any(_matches_type(value, option) for option in options)
        case _:
            return False


def _matches_single_type(value: JsonValue | None, schema_type: str) -> bool:
    match schema_type:
        case "object":
            return _as_object(value) is not None
        case "array":
            return _as_list(value) is not None
        case "string":
            return isinstance(value, str)
        case "boolean":
            return isinstance(value, bool)
        case "integer":
            return isinstance(value, int) and not isinstance(value, bool)
        case "number":
            return isinstance(value, int | float) and not isinstance(value, bool)
        case "null":
            return value is None
        case _:
            return False
