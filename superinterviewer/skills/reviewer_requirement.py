from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias

from superinterviewer.contracts.skill_contract_validate import JsonObject, JsonValue, REVIEWER_OUTPUT_TYPES


RequiresReviewer: TypeAlias = bool | Literal["是", "条件需要"]

DEFAULT_REQUIREMENTS_DIR: Final = Path(__file__).resolve().parent / "fixtures" / "reviewer_requirements"
REQUIREMENT_FILE_NAMES: Final = {output_type: f"{output_type}.json" for output_type in REVIEWER_OUTPUT_TYPES}


@dataclass(frozen=True, slots=True)
class ReviewerRequirement:
    output_type: str
    requires_reviewer: RequiresReviewer
    blocking_conditions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class UnknownOutputTypeError(Exception):
    output_type: str
    supported_output_types: tuple[str, ...] = REVIEWER_OUTPUT_TYPES

    def __str__(self) -> str:
        return f"Unknown reviewer output_type: {self.output_type}"


@dataclass(frozen=True, slots=True)
class ReviewerRequirementConfigError(Exception):
    path: Path
    field: str
    reason: str

    def __str__(self) -> str:
        return f"{self.path}: {self.field} {self.reason}"


class ReviewerRequirementRegistry:
    def __init__(self, requirements_dir: Path | str = DEFAULT_REQUIREMENTS_DIR) -> None:
        self._requirements_dir = Path(requirements_dir)

    def get(self, output_type: str) -> ReviewerRequirement:
        if output_type not in REQUIREMENT_FILE_NAMES:
            raise UnknownOutputTypeError(output_type)
        path = self._requirements_dir / REQUIREMENT_FILE_NAMES[output_type]
        return _parse_requirement(_load_json(path), path, output_type)


def _load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _parse_requirement(value: JsonValue, path: Path, expected_output_type: str) -> ReviewerRequirement:
    data = _object_or_error(value, path, "ReviewerRequirement")
    output_type = _string_or_error(data.get("output_type"), path, "output_type")
    if output_type != expected_output_type:
        raise ReviewerRequirementConfigError(path, "output_type", f"must be {expected_output_type}")
    return ReviewerRequirement(
        output_type=output_type,
        requires_reviewer=_requires_reviewer_or_error(data.get("requires_reviewer"), path),
        blocking_conditions=_string_tuple_or_error(data.get("blocking_conditions"), path, "blocking_conditions"),
    )


def _object_or_error(value: JsonValue | None, path: Path, field: str) -> JsonObject:
    match value:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-object values.
        case dict() as data:
            return data
        case _:
            raise ReviewerRequirementConfigError(path, field, "must be an object")


def _string_or_error(value: JsonValue | None, path: Path, field: str) -> str:
    match value:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-string values.
        case str() as text:
            return text
        case _:
            raise ReviewerRequirementConfigError(path, field, "must be a string")


def _requires_reviewer_or_error(value: JsonValue | None, path: Path) -> RequiresReviewer:
    match value:  # noqa: MATCH_OK - JSON boundary parser accepts schema-backed literal values.
        case bool() as flag:
            return flag
        case "是":
            return "是"
        case "条件需要":
            return "条件需要"
        case _:
            raise ReviewerRequirementConfigError(path, "requires_reviewer", "must match ReviewerRequirement schema")


def _string_tuple_or_error(value: JsonValue | None, path: Path, field: str) -> tuple[str, ...]:
    match value:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-array values.
        case list() as items:
            strings: list[str] = []
            for index, item in enumerate(items):
                match item:  # noqa: MATCH_OK - JSON boundary parser intentionally accepts non-string items.
                    case str() as text:
                        strings.append(text)
                    case _:
                        raise ReviewerRequirementConfigError(path, f"{field}[{index}]", "must be a string")
            return tuple(strings)
        case _:
            raise ReviewerRequirementConfigError(path, field, "must be a list")
