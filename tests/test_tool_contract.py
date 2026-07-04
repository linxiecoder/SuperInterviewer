from __future__ import annotations

import json
import subprocess
import sys
import unittest
from collections.abc import Sequence
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CONTRACTS_DIR: Final = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures"

TOOL_REQUEST_FIELDS: Final = {
    "schema_version",
    "request_id",
    "task_id",
    "caller",
    "tool_name",
    "operation",
    "scope",
    "privacy_class",
    "arguments",
    "source_refs_required",
    "created_at",
}
TOOL_SCOPE_FIELDS: Final = {"scope_type", "session_id", "resource_ids"}
TOOL_RESULT_FIELDS: Final = {
    "schema_version",
    "result_id",
    "request_id",
    "tool_name",
    "status",
    "data",
    "source_refs",
    "warnings",
    "error",
    "privacy_summary",
    "created_at",
}
TOOL_RESULT_STATUSES: Final = ["ok", "denied", "error"]
TOOL_RESULT_FORBIDDEN_FIELDS: Final = ["event_type", "state_change", "DomainEvent"]
TOOL_SPEC_FIELDS: Final = {
    "tool_name",
    "version",
    "operations",
    "input_schema",
    "output_schema",
    "allowed_callers",
    "allowed_scopes",
    "privacy_class",
    "source_refs_required",
    "is_remote",
    "enabled",
    "write_capability",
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


def require_sequence(test_case: unittest.TestCase, value: JsonValue, label: str) -> Sequence[JsonValue]:
    match value:
        case list() as items:
            return items
        case unreachable:
            test_case.fail(f"{label} must be a list, got {type(unreachable).__name__}")


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        match item:
            case str() as text:
                texts.append(text)
            case unreachable:
                test_case.fail(f"{label}[{index}] must be a string, got {type(unreachable).__name__}")
    return texts


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case unreachable:
            test_case.fail(f"{label} must be a string, got {type(unreachable).__name__}")


class ToolSchemaShapeTests(unittest.TestCase):
    def test_tool_request_fields_and_common_type_refs_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "tool.schema.json"), "tool.schema")

        # When
        defs = require_object(self, schema["$defs"], "$defs")
        request = require_object(self, defs["ToolRequest"], "ToolRequest")
        request_properties = require_object(self, request["properties"], "ToolRequest.properties")
        scope = require_object(self, request_properties["scope"], "ToolRequest.scope")

        # Then
        self.assertEqual(TOOL_REQUEST_FIELDS, set(require_string_list(self, request["required"], "ToolRequest.required")))
        self.assertEqual("tool_request.v1", require_object(self, request_properties["schema_version"], "schema_version")["const"])
        self.assertEqual(TOOL_SCOPE_FIELDS, set(require_string_list(self, scope["required"], "scope.required")))
        self.assertEqual("common_types.schema.json#/$defs/PrivacyClass", require_object(self, request_properties["privacy_class"], "privacy_class")["$ref"])
        self.assertNotIn("PrivacyClass", defs)

    def test_tool_result_fields_status_and_forbidden_fields_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "tool.schema.json"), "tool.schema")

        # When
        defs = require_object(self, schema["$defs"], "$defs")
        result = require_object(self, defs["ToolResult"], "ToolResult")
        result_properties = require_object(self, result["properties"], "ToolResult.properties")
        source_refs = require_object(self, result_properties["source_refs"], "source_refs")

        # Then
        self.assertEqual(TOOL_RESULT_FIELDS, set(require_string_list(self, result["required"], "ToolResult.required")))
        self.assertEqual("tool_result.v1", require_object(self, result_properties["schema_version"], "schema_version")["const"])
        self.assertEqual(TOOL_RESULT_STATUSES, require_string_list(self, require_object(self, result_properties["status"], "status")["enum"], "status.enum"))
        self.assertEqual("common_types.schema.json#/$defs/SourceRef", require_object(self, source_refs["items"], "source_refs.items")["$ref"])
        self.assertEqual(TOOL_RESULT_FORBIDDEN_FIELDS, require_string_list(self, result["x-forbidden-fields"], "x-forbidden-fields"))
        for forbidden in TOOL_RESULT_FORBIDDEN_FIELDS:
            self.assertNotIn(forbidden, result_properties)

    def test_tool_spec_fields_and_refs_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "tool_spec.schema.json"), "tool_spec.schema")

        # When
        properties = require_object(self, schema["properties"], "ToolSpec.properties")
        operations = require_object(self, properties["operations"], "operations")

        # Then
        self.assertEqual(TOOL_SPEC_FIELDS, set(require_string_list(self, schema["required"], "ToolSpec.required")))
        self.assertEqual("common_types.schema.json#/$defs/PrivacyClass", require_object(self, properties["privacy_class"], "privacy_class")["$ref"])
        self.assertEqual(["read", "write"], require_string_list(self, require_object(self, operations["items"], "operations.items")["enum"], "operations.enum"))
        self.assertIn("ToolSpec 独立成文件", require_string(self, schema["x-organization-note"], "x-organization-note"))


class ToolFixtureFileTests(unittest.TestCase):
    def test_tool_request_fixtures_when_loaded(self) -> None:
        # Given
        fixture_dir = FIXTURES_DIR / "tool_request"

        # When
        valid = require_object(self, load_json(fixture_dir / "valid.json"), "tool_request valid")
        invalid_cases = [
            require_object(self, load_json(fixture_dir / "missing_scope_type.json"), "missing_scope_type"),
            require_object(self, load_json(fixture_dir / "empty_scope_type.json"), "empty_scope_type"),
        ]

        # Then
        self.assertEqual("tool_request.v1", valid["schema_version"])
        self.assertEqual(
            {"missing_scope_type", "empty_scope_type"},
            {require_string(self, case["name"], "case.name") for case in invalid_cases},
        )

    def test_tool_result_fixtures_when_loaded(self) -> None:
        # Given
        fixture_dir = FIXTURES_DIR / "tool_result"

        # When
        valid = require_object(self, load_json(fixture_dir / "valid.json"), "tool_result valid")
        invalid_cases = [
            require_object(self, load_json(fixture_dir / "invalid_status_success.json"), "invalid_status_success"),
            require_object(self, load_json(fixture_dir / "forbidden_event_type.json"), "forbidden_event_type"),
        ]

        # Then
        self.assertEqual("ok", valid["status"])
        self.assertEqual(
            {"invalid_status_success", "forbidden_event_type"},
            {require_string(self, case["name"], "case.name") for case in invalid_cases},
        )

    def test_tool_spec_fixtures_when_loaded(self) -> None:
        # Given
        fixture_dir = FIXTURES_DIR / "tool_spec"

        # When
        valid = require_object(self, load_json(fixture_dir / "valid.json"), "tool_spec valid")
        invalid_cases = [
            require_object(self, load_json(fixture_dir / "missing_tool_name.json"), "missing_tool_name"),
            require_object(self, load_json(fixture_dir / "invalid_privacy_class.json"), "invalid_privacy_class"),
        ]

        # Then
        self.assertEqual("read_session_events", valid["tool_name"])
        self.assertEqual(
            {"missing_tool_name", "invalid_privacy_class"},
            {require_string(self, case["name"], "case.name") for case in invalid_cases},
        )


class ToolValidationEntrypointTests(unittest.TestCase):
    def test_validate_entrypoint_when_run_against_all_tool_fixtures(self) -> None:
        # Given
        script = CONTRACTS_DIR / "validate.py"

        # When
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            check=False,
            text=True,
        )

        # Then
        self.assertEqual(0, result.returncode, msg=f"stdout={result.stdout}\nstderr={result.stderr}")
        report = require_object(self, json.loads(result.stdout), "validation report")
        self.assertEqual(True, report["ok"])
        rows = require_sequence(self, report["results"], "results")
        actual_by_fixture = {
            require_string(self, require_object(self, row, "row")["fixture"], "row.fixture"): require_string(
                self,
                require_object(self, row, "row")["actual"],
                "row.actual",
            )
            for row in rows
        }
        self.assertEqual("accepted", actual_by_fixture["tool_request/valid.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_request/missing_scope_type.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_request/empty_scope_type.json"])
        self.assertEqual("accepted", actual_by_fixture["tool_result/valid.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_result/invalid_status_success.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_result/forbidden_event_type.json"])
        self.assertEqual("accepted", actual_by_fixture["tool_spec/valid.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_spec/missing_tool_name.json"])
        self.assertEqual("rejected", actual_by_fixture["tool_spec/invalid_privacy_class.json"])


if __name__ == "__main__":
    unittest.main()
