from __future__ import annotations

import json
import unittest
from pathlib import Path
from types import NoneType
from typing import TypeAlias


ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR = CONTRACTS_DIR / "fixtures"
AGENT_DRAFT_SCHEMA = CONTRACTS_DIR / "agent_draft.schema.json"

JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

AGENT_DRAFT_FIELDS = {
    "schema_version",
    "draft_id",
    "task_id",
    "session_id",
    "agent_id",
    "skill_id",
    "output_type",
    "content",
    "source_refs",
    "confidence",
    "warnings",
    "audit_summary",
    "created_at",
}
AGENT_IDS = [
    "PlannerAgent",
    "WriterAgent",
    "EvaluatorAgent",
    "ConflictAgent",
    "ReportAgent",
    "StoryAgent",
    "ReviewerAgent",
]
OUTPUT_TYPES = [
    "coverage_plan",
    "question",
    "feedback",
    "conflict",
    "next_actions",
    "report",
    "story_card",
]
FORBIDDEN_FIELDS = [
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
]
EXPECTED_OUTPUT_BY_AGENT = {
    "PlannerAgent": "coverage_plan",
    "WriterAgent": "question",
    "EvaluatorAgent": "feedback",
    "ConflictAgent": "conflict",
    "ReportAgent": "report",
    "StoryAgent": "story_card",
    "ReviewerAgent": "next_actions",
}


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def require_object(test_case: unittest.TestCase, value: JsonValue, label: str) -> JsonObject:
    match value:
        case dict() as data:
            return data
        case unreachable:
            test_case.fail(f"{label} must be an object, got {type(unreachable).__name__}")


def require_string_list(
    test_case: unittest.TestCase,
    value: JsonValue,
    label: str,
) -> list[str]:
    match value:
        case list() as items:
            texts: list[str] = []
            for index, item in enumerate(items):
                match item:
                    case str() as text:
                        texts.append(text)
                    case unreachable:
                        test_case.fail(
                            f"{label}[{index}] must be a string, got {type(unreachable).__name__}",
                        )
            return texts
        case unreachable:
            test_case.fail(f"{label} must be a list, got {type(unreachable).__name__}")


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case unreachable:
            test_case.fail(f"{label} must be a string, got {type(unreachable).__name__}")


def require_sequence(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[JsonValue]:
    match value:
        case list() as items:
            return items
        case unreachable:
            test_case.fail(f"{label} must be a list, got {type(unreachable).__name__}")


def as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict() as data:
            return data
        case _:
            return None


def as_sequence(value: JsonValue) -> list[JsonValue] | None:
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


def forbidden_field_errors(value: JsonValue, path: str) -> list[str]:
    match value:
        case dict() as data:
            errors: list[str] = []
            for key, nested in data.items():
                next_path = f"{path}.{key}"
                if key in FORBIDDEN_FIELDS:
                    errors.append(f"{key} is forbidden at {next_path}")
                errors.extend(forbidden_field_errors(nested, next_path))
            return errors
        case list() as items:
            errors: list[str] = []
            for index, nested in enumerate(items):
                errors.extend(forbidden_field_errors(nested, f"{path}[{index}]"))
            return errors
        case _:
            return []


def validate_agent_draft(value: JsonValue) -> list[str]:
    data = as_object(value)
    if data is None:
        return ["AgentDraft must be an object"]

    errors: list[str] = []
    for field in sorted(AGENT_DRAFT_FIELDS):
        if field not in data:
            errors.append(f"{field} is required")

    if data.get("schema_version") != "agent_draft.v1":
        errors.append("schema_version must be agent_draft.v1")
    if data.get("agent_id") not in AGENT_IDS:
        errors.append("agent_id is not allowed")
    if data.get("output_type") not in OUTPUT_TYPES:
        errors.append("output_type is not allowed")

    agent_id = as_string(data.get("agent_id"))
    output_type = as_string(data.get("output_type"))
    if agent_id is not None and output_type is not None:
        expected_output = EXPECTED_OUTPUT_BY_AGENT.get(agent_id)
        if expected_output is not None and output_type != expected_output:
            errors.append("output_type does not match agent_id")

    source_refs = as_sequence(data.get("source_refs"))
    if source_refs is None or len(source_refs) == 0:
        errors.append("source_refs must not be empty")
    if as_object(data.get("content")) is None:
        errors.append("content must be an object")

    errors.extend(forbidden_field_errors(data, "$"))
    return errors
