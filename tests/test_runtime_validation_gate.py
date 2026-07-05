from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from types import NoneType
from typing import TypeAlias
from unittest.mock import patch

import superinterviewer.runtime.validation_gate as validation_gate_module
from superinterviewer.runtime.validation_gate import (
    RuntimeValidationGate,
    ValidationResult,
    validate_agent_draft,
    validate_review_result,
    validate_tool_result,
)


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = ROOT / "superinterviewer" / "contracts" / "fixtures"


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        result: JsonValue = json.load(handle)
    return result


def require_object(test_case: unittest.TestCase, value: JsonValue, label: str) -> JsonObject:
    match value:
        case dict() as data:
            return data
        case unreachable:
            test_case.fail(f"{label} must be an object, got {type(unreachable).__name__}")


def require_cases(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[JsonObject]:
    data = require_object(test_case, value, label)
    match data["cases"]:
        case list() as cases:
            return [require_object(test_case, item, f"{label}.cases") for item in cases]
        case unreachable:
            test_case.fail(f"{label}.cases must be a list, got {type(unreachable).__name__}")


def clone_object(value: JsonObject) -> JsonObject:
    result: JsonValue = copy.deepcopy(value)
    match result:
        case dict() as data:
            return data
        case unreachable:
            raise AssertionError(f"deepcopy returned {type(unreachable).__name__}")


class RuntimeValidationGateAgentDraftTests(unittest.TestCase):
    def setUp(self) -> None:
        fixture = require_object(self, load_json(FIXTURES_DIR / "agent_draft_valid.json"), "agent_draft_valid")
        drafts = fixture["drafts"]
        match drafts:
            case [dict() as first, *_]:
                self.valid_draft = first
            case unreachable:
                self.fail(f"agent_draft_valid.drafts must contain objects, got {type(unreachable).__name__}")

    def test_validate_agent_draft_accepts_valid_fixture_when_contract_fields_are_complete(self) -> None:
        # Given
        draft = clone_object(self.valid_draft)

        # When
        result = validate_agent_draft(draft)

        # Then
        self.assertEqual(ValidationResult(valid=True), result)

    def test_validate_agent_draft_rejects_forbidden_fields_when_top_level_or_content_contains_them(self) -> None:
        # Given
        cases = require_cases(self, load_json(FIXTURES_DIR / "agent_draft_invalid.json"), "agent_draft_invalid")
        expected_names = {
            "content_contains_forbidden_next_state",
            "top_level_contains_forbidden_event_type",
            "content_contains_forbidden_state_change",
            "content_contains_forbidden_transition",
            "top_level_contains_forbidden_commit_intent",
        }
        forbidden_cases = [
            case for case in cases if case["name"] in expected_names
        ]

        # When / Then
        self.assertEqual(len(expected_names), len(forbidden_cases))
        for case in forbidden_cases:
            data = require_object(self, case["data"], str(case["name"]))
            result = validate_agent_draft(data)
            self.assertEqual(False, result.valid, msg=str(case["name"]))
            self.assertIn("forbidden", result.reason or "")
            self.assertIn(str(case["expected_error"]).split(" ")[0], result.violated_field or "")

    def test_validate_agent_draft_rejects_every_missing_required_field_when_each_is_absent(self) -> None:
        # Given
        schema = require_object(self, load_json(ROOT / "superinterviewer" / "contracts" / "agent_draft.schema.json"), "agent_draft_schema")
        required_fields = schema["required"]
        match required_fields:
            case list() as fields:
                required_names = [str(field) for field in fields]
            case unreachable:
                self.fail(f"agent_draft_schema.required must be a list, got {type(unreachable).__name__}")

        # When / Then
        for field in required_names:
            with self.subTest(field=field):
                draft = clone_object(self.valid_draft)
                del draft[field]
                result = validate_agent_draft(draft)

                self.assertEqual(False, result.valid)
                self.assertEqual(field, result.violated_field)

    def test_validate_agent_draft_rejects_invalid_enums_when_agent_output_or_confidence_is_unknown(self) -> None:
        for field, bad_value in [
            ("agent_id", "AdminAgent"),
            ("output_type", "transcript"),
            ("confidence", "certain"),
        ]:
            # Given
            draft = clone_object(self.valid_draft)
            draft[field] = bad_value

            # When
            result = validate_agent_draft(draft)

            # Then
            self.assertEqual(False, result.valid, msg=field)
            self.assertEqual(field, result.violated_field)

    def test_validate_agent_draft_rejects_tool_result_output_type_at_runtime_boundary(self) -> None:
        # Given
        draft = clone_object(self.valid_draft)
        draft["output_type"] = "tool_result"

        # When
        result = validate_agent_draft(draft)

        # Then
        self.assertEqual(False, result.valid)
        self.assertEqual("output_type", result.violated_field)
        self.assertIn("tool_result", result.reason or "")

    def test_validate_agent_draft_rejects_empty_or_malformed_source_refs_when_runtime_source_check_runs(self) -> None:
        for source_refs, expected_field in [
            ([], "source_refs"),
            ([{"source_type": "unknown", "source_id": "src", "path": "p", "span": {"start": 0, "end": 1}, "summary": "s"}], "source_refs[0].source_type"),
            ([{"source_type": "job", "source_id": "src", "path": "p", "span": {"start": 0, "end": 1}}], "source_refs[0].summary"),
        ]:
            # Given
            draft = clone_object(self.valid_draft)
            draft["source_refs"] = source_refs

            # When
            result = validate_agent_draft(draft)

            # Then
            self.assertEqual(False, result.valid, msg=expected_field)
            self.assertEqual(expected_field, result.violated_field)

    def test_validate_agent_draft_rejects_hidden_chain_of_thought_markers_when_text_or_keys_expose_them(self) -> None:
        for configure, expected_field in [
            (lambda draft: draft.update({"audit_summary": "chain-of-thought: private notes"}), "audit_summary"),
            (lambda draft: draft.update({"audit_summary": "审核摘要包含 chain-of-thought 私有过程"}), "audit_summary"),
            (lambda draft: draft.update({"audit_summary": "思维链：不应保存"}), "audit_summary"),
            (lambda draft: require_object(self, draft["content"], "content").update({"chain_of_thought": "hidden"}), "content.chain_of_thought"),
        ]:
            # Given
            draft = clone_object(self.valid_draft)
            configure(draft)

            # When
            result = validate_agent_draft(draft)

            # Then
            self.assertEqual(False, result.valid, msg=expected_field)
            self.assertEqual(expected_field, result.violated_field)
            self.assertIn("hidden chain-of-thought", result.reason or "")


class RuntimeValidationGateToolResultTests(unittest.TestCase):
    def setUp(self) -> None:
        self.valid_result = require_object(self, load_json(FIXTURES_DIR / "tool_result" / "valid.json"), "tool_result_valid")

    def test_validate_tool_result_accepts_valid_fixture_when_source_refs_are_present(self) -> None:
        # Given
        result_data = clone_object(self.valid_result)

        # When
        result = validate_tool_result(result_data)

        # Then
        self.assertEqual(ValidationResult(valid=True), result)

    def test_validate_tool_result_rejects_forbidden_fields_when_tool_result_leaks_state_or_events(self) -> None:
        for field in ["event_type", "state_change", "DomainEvent"]:
            # Given
            result_data = clone_object(self.valid_result)
            result_data[field] = "leak"

            # When
            result = validate_tool_result(result_data)

            # Then
            self.assertEqual(False, result.valid, msg=field)
            self.assertEqual(field, result.violated_field)

    def test_validate_tool_result_rejects_invalid_status_or_missing_ok_source_refs_when_runtime_check_runs(self) -> None:
        for configure, expected_field in [
            (lambda result_data: result_data.update({"status": "success"}), "status"),
            (lambda result_data: result_data.update({"source_refs": []}), "source_refs"),
        ]:
            # Given
            result_data = clone_object(self.valid_result)
            configure(result_data)

            # When
            result = validate_tool_result(result_data)

            # Then
            self.assertEqual(False, result.valid, msg=expected_field)
            self.assertEqual(expected_field, result.violated_field)

    def test_validate_tool_result_rejects_empty_ok_source_refs_when_source_refs_are_required(self) -> None:
        # Given
        result_data = clone_object(self.valid_result)
        result_data["source_refs"] = []

        # When
        result = validate_tool_result(result_data, source_refs_required=True)

        # Then
        self.assertEqual(False, result.valid)
        self.assertEqual("source_refs", result.violated_field)

    def test_validate_tool_result_accepts_empty_ok_source_refs_when_caller_marks_source_refs_optional(self) -> None:
        # Given
        result_data = clone_object(self.valid_result)
        result_data["source_refs"] = []

        # When
        result = RuntimeValidationGate().validate_tool_result(result_data, source_refs_required=False)

        # Then
        self.assertEqual(ValidationResult(valid=True), result)


class RuntimeValidationGateReviewResultTests(unittest.TestCase):
    def setUp(self) -> None:
        self.valid_result = require_object(self, load_json(FIXTURES_DIR / "review_result" / "accepted.json"), "review_result_valid")

    def test_validate_review_result_accepts_valid_fixture_when_policy_checks_are_complete(self) -> None:
        # Given
        review_result = clone_object(self.valid_result)

        # When
        result = validate_review_result(review_result)

        # Then
        self.assertEqual(ValidationResult(valid=True), result)

    def test_validate_review_result_rejects_missing_fields_invalid_decision_or_policy_type_errors(self) -> None:
        for configure, expected_field in [
            (lambda review_result: review_result.pop("review_id"), "review_id"),
            (lambda review_result: review_result.update({"decision": "pending"}), "decision"),
            (
                lambda review_result: require_object(self, review_result["policy_checks"], "policy_checks").update(
                    {"domain_scope_valid": "yes"}
                ),
                "policy_checks.domain_scope_valid",
            ),
        ]:
            # Given
            review_result = clone_object(self.valid_result)
            configure(review_result)

            # When
            result = validate_review_result(review_result)

            # Then
            self.assertEqual(False, result.valid, msg=expected_field)
            self.assertEqual(expected_field, result.violated_field)

    def test_validate_review_result_rejects_accepted_decision_when_state_valid_is_false(self) -> None:
        # Given
        review_result = clone_object(self.valid_result)
        require_object(self, review_result["policy_checks"], "policy_checks")["state_valid"] = False

        # When
        result = validate_review_result(review_result)

        # Then
        self.assertEqual(False, result.valid)
        self.assertEqual("policy_checks.state_valid", result.violated_field)


class RuntimeValidationGateBoundaryTests(unittest.TestCase):
    def test_validate_agent_draft_does_not_reopen_schema_files_after_module_import(self) -> None:
        # Given
        draft = require_object(self, load_json(FIXTURES_DIR / "agent_draft_valid.json"), "agent_draft_valid")
        drafts = draft["drafts"]
        match drafts:
            case [dict() as first, *_]:
                valid_draft = clone_object(first)
            case unreachable:
                self.fail(f"agent_draft_valid.drafts must contain objects, got {type(unreachable).__name__}")
        original_open = Path.open
        opened_schema_paths: list[Path] = []

        def record_open(
            path: Path,
            mode: str = "r",
            buffering: int = -1,
            encoding: str | None = None,
            errors: str | None = None,
            newline: str | None = None,
        ):
            if path in {
                validation_gate_module.AGENT_DRAFT_SCHEMA_PATH,
                validation_gate_module.COMMON_TYPES_SCHEMA_PATH,
            }:
                opened_schema_paths.append(path)
            return original_open(path, mode, buffering, encoding, errors, newline)

        # When
        with patch.object(Path, "open", record_open):
            first_result = validate_agent_draft(clone_object(valid_draft))
            second_result = validate_agent_draft(clone_object(valid_draft))

        # Then
        self.assertEqual(ValidationResult(valid=True), first_result)
        self.assertEqual(ValidationResult(valid=True), second_result)
        self.assertEqual([], opened_schema_paths)

    def test_runtime_validation_gate_keeps_entries_independent_when_one_type_is_invalid(self) -> None:
        # Given
        gate = RuntimeValidationGate()
        invalid_draft = require_object(self, load_json(FIXTURES_DIR / "agent_draft_invalid.json"), "agent_draft_invalid")
        tool_result = require_object(self, load_json(FIXTURES_DIR / "tool_result" / "valid.json"), "tool_result_valid")
        review_result = require_object(self, load_json(FIXTURES_DIR / "review_result" / "accepted.json"), "review_result_valid")
        cases = require_cases(self, invalid_draft, "agent_draft_invalid")

        # When
        draft_result = gate.validate_agent_draft(require_object(self, cases[0]["data"], "invalid draft"))
        tool_validation = gate.validate_tool_result(tool_result)
        review_validation = gate.validate_review_result(review_result)

        # Then
        self.assertEqual(False, draft_result.valid)
        self.assertEqual(ValidationResult(valid=True), tool_validation)
        self.assertEqual(ValidationResult(valid=True), review_validation)

    def test_validation_result_exposes_no_flow_action_when_returned(self) -> None:
        # Given
        result = ValidationResult(valid=False, reason="invalid", violated_field="field")

        # When
        fields = set(result.__dataclass_fields__)

        # Then
        self.assertEqual({"valid", "reason", "violated_field"}, fields)
        self.assertFalse(hasattr(result, "next_action"))
        self.assertFalse(hasattr(result, "transition"))
        self.assertFalse(hasattr(result, "state_change"))


if __name__ == "__main__":
    unittest.main()
