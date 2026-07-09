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
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures" / "cli_view_model"

CLI_VIEW_MODEL_FIELDS: Final = {
    "schema_version",
    "session_id",
    "lifecycle_state",
    "blocking_issue",
    "state_decision",
    "allowed_actions",
    "current_question",
    "feedback_summary",
    "coverage_analysis",
    "conflict_resolution",
    "next_actions",
    "report_path",
    "story_deposit_summary",
    "message",
    "source_refs",
    "privacy_summary",
}
ALLOWED_ACTIONS: Final = [
    "answer",
    "follow_up",
    "repeat_answer",
    "select_coverage",
    "end_session",
    "generate_report",
    "deposit_story",
    "handle_conflict",
    "view_evidence",
    "view_report",
    "view_story_library",
    "view_history",
    "exit",
]
FR9_NEXT_ACTIONS: Final = [
    "follow_up",
    "repeat_answer",
    "select_coverage",
    "end_session",
]
INVALID_FIXTURES: Final = {
    "invalid_action_enum.json",
    "invalid_forbidden_field.json",
    "invalid_lifecycle_state.json",
    "invalid_missing_training_disclaimer.json",
    "invalid_next_action_generate_report.json",
    "invalid_source_ref_missing_summary.json",
}


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def require_object(test_case: unittest.TestCase, value: JsonValue, label: str) -> JsonObject:
    match value:  # noqa: MATCH_OK
        case dict() as data:
            return data
        case unreachable:
            test_case.fail(f"{label} must be an object, got {type(unreachable).__name__}")


def require_sequence(test_case: unittest.TestCase, value: JsonValue, label: str) -> Sequence[JsonValue]:
    match value:  # noqa: MATCH_OK
        case list() as items:
            return items
        case unreachable:
            test_case.fail(f"{label} must be a list, got {type(unreachable).__name__}")


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:  # noqa: MATCH_OK
        case str() as text:
            return text
        case unreachable:
            test_case.fail(f"{label} must be a string, got {type(unreachable).__name__}")


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        match item:  # noqa: MATCH_OK
            case str() as text:
                texts.append(text)
            case unreachable:
                test_case.fail(f"{label}[{index}] must be a string, got {type(unreachable).__name__}")
    return texts


class CliViewModelSchemaShapeTests(unittest.TestCase):
    def test_top_level_fields_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "cli_view_model.schema.json"), "cli schema")

        # When
        properties = require_object(self, schema["properties"], "root.properties")

        # Then
        self.assertEqual(CLI_VIEW_MODEL_FIELDS, set(require_string_list(self, schema["required"], "root.required")))
        self.assertEqual("cli_view_model.v1", require_object(self, properties["schema_version"], "schema_version")["const"])
        self.assertEqual(
            ["in_progress", "pending_report", "completed", None],
            require_object(self, properties["lifecycle_state"], "lifecycle_state")["enum"],
        )
        self.assertEqual([None, "fact_conflict"], require_object(self, properties["blocking_issue"], "blocking_issue")["enum"])
        self.assertEqual(["Allowed", "Blocked", "ReadOnly"], require_string_list(self, require_object(self, properties["state_decision"], "state_decision")["enum"], "state_decision.enum"))

    def test_nested_structures_and_common_type_refs_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "cli_view_model.schema.json"), "cli schema")

        # When
        defs = require_object(self, schema["$defs"], "$defs")
        current_question = require_object(self, defs["CurrentQuestion"], "CurrentQuestion")
        feedback_summary = require_object(self, defs["FeedbackSummary"], "FeedbackSummary")
        score = require_object(self, defs["FeedbackScore"], "FeedbackScore")
        story_deposit = require_object(self, defs["StoryDepositSummary"], "StoryDepositSummary")
        coverage_analysis = require_object(self, defs["CoverageAnalysis"], "CoverageAnalysis")
        conflict_resolution = require_object(self, defs["ConflictResolution"], "ConflictResolution")
        source_refs = require_object(self, require_object(self, schema["properties"], "properties")["source_refs"], "source_refs")

        # Then
        self.assertEqual(
            {"question_id", "question_text", "coverage_id", "coverage_name", "rationale", "source_refs"},
            set(require_string_list(self, current_question["required"], "CurrentQuestion.required")),
        )
        self.assertEqual({"has_feedback", "reference_answer_available", "reference_answer", "source_refs"}, set(require_string_list(self, feedback_summary["required"], "FeedbackSummary.required")))
        self.assertEqual({"weighted_total", "dimensions", "training_disclaimer"}, set(require_string_list(self, score["required"], "FeedbackScore.required")))
        self.assertIn("训练用途边界声明", require_string(self, require_object(self, require_object(self, score["properties"], "score.properties")["training_disclaimer"], "training_disclaimer")["description"], "training_disclaimer.description"))
        self.assertEqual({"status", "items"}, set(require_string_list(self, coverage_analysis["required"], "CoverageAnalysis.required")))
        self.assertEqual({"conflict_id", "evidence", "options", "impact_summary"}, set(require_string_list(self, conflict_resolution["required"], "ConflictResolution.required")))
        self.assertEqual({"candidate_count", "unreviewed_card_count", "card_paths"}, set(require_string_list(self, story_deposit["required"], "StoryDepositSummary.required")))
        self.assertEqual("common_types.schema.json#/$defs/SourceRef", require_object(self, source_refs["items"], "source_refs.items")["$ref"])

    def test_allowed_actions_and_forbidden_fields_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "cli_view_model.schema.json"), "cli schema")

        # When
        defs = require_object(self, schema["$defs"], "$defs")
        allowed_action = require_object(self, defs["AllowedAction"], "AllowedAction")
        action = require_object(self, require_object(self, allowed_action["properties"], "AllowedAction.properties")["action"], "action")
        next_action = require_object(self, defs["NextAction"], "NextAction")
        next_action_value = require_object(self, require_object(self, next_action["properties"], "NextAction.properties")["action"], "next_action.action")

        # Then
        self.assertEqual({"action", "label", "reason"}, set(require_string_list(self, allowed_action["required"], "AllowedAction.required")))
        self.assertEqual(ALLOWED_ACTIONS, require_string_list(self, action["enum"], "allowed_actions.action.enum"))
        self.assertEqual(FR9_NEXT_ACTIONS, require_string_list(self, next_action_value["enum"], "next_actions.action.enum"))
        self.assertIn("StateGuard", require_string(self, schema["x-state-aware-allowed-actions"], "state aware note"))
        self.assertEqual(
            ["event_type", "state_change", "DomainEvent", "hidden_chain_of_thought", "完整简历正文", "完整回答正文", "完整故事卡片正文"],
            require_string_list(self, schema["x-forbidden-fields"], "forbidden fields"),
        )


class CliViewModelFixtureTests(unittest.TestCase):
    def test_success_fixtures_when_loaded(self) -> None:
        # Given
        fixture_files = {path.name for path in FIXTURES_DIR.glob("*.json") if path.name.startswith("success_")}

        # When
        full = require_object(self, load_json(FIXTURES_DIR / "success_full.json"), "success full")
        conflict = require_object(self, load_json(FIXTURES_DIR / "success_fact_conflict_narrowed.json"), "success conflict")
        conflict_actions = [
            require_string(self, require_object(self, action, "allowed action")["action"], "action")
            for action in require_sequence(self, conflict["allowed_actions"], "conflict.allowed_actions")
        ]

        # Then
        self.assertEqual({"success_full.json", "success_fact_conflict_narrowed.json"}, fixture_files)
        self.assertEqual("cli_view_model.v1", full["schema_version"])
        self.assertIsNotNone(full["current_question"])
        self.assertIsNotNone(require_object(self, full["feedback_summary"], "feedback_summary")["score"])
        self.assertIsNotNone(require_object(self, full["feedback_summary"], "feedback_summary")["reference_answer"])
        self.assertEqual("需加强", require_object(self, full["coverage_analysis"], "coverage_analysis")["status"])
        self.assertEqual(["view_evidence", "handle_conflict", "end_session"], conflict_actions)
        self.assertEqual(4, len(require_sequence(self, require_object(self, conflict["conflict_resolution"], "conflict_resolution")["options"], "conflict.options")))
        self.assertNotIn("answer", conflict_actions)
        self.assertNotIn("generate_report", conflict_actions)

    def test_invalid_fixtures_when_loaded(self) -> None:
        # Given
        fixture_files = {path.name for path in FIXTURES_DIR.glob("*.json") if path.name.startswith("invalid_")}

        # When
        cases = {name: require_object(self, load_json(FIXTURES_DIR / name), name) for name in INVALID_FIXTURES}

        # Then
        self.assertEqual(INVALID_FIXTURES, fixture_files)
        self.assertEqual("allowed_actions[0].action is not allowed", cases["invalid_action_enum.json"]["expected_error"])
        self.assertEqual("event_type is not allowed", cases["invalid_forbidden_field.json"]["expected_error"])
        self.assertEqual("lifecycle_state is not allowed", cases["invalid_lifecycle_state.json"]["expected_error"])
        self.assertEqual("feedback_summary.score.training_disclaimer is required", cases["invalid_missing_training_disclaimer.json"]["expected_error"])
        self.assertEqual("next_actions[0].action is not allowed", cases["invalid_next_action_generate_report.json"]["expected_error"])
        self.assertEqual("source_refs[0].summary is required", cases["invalid_source_ref_missing_summary.json"]["expected_error"])


class CliViewModelValidationEntrypointTests(unittest.TestCase):
    def test_validate_cli_view_model_when_run_against_fixtures(self) -> None:
        # Given
        from superinterviewer.contracts.cli_view_model_validate import validate_cli_view_model

        valid = require_object(self, load_json(FIXTURES_DIR / "success_full.json"), "success full")
        invalid_cases = [require_object(self, load_json(FIXTURES_DIR / name), name) for name in sorted(INVALID_FIXTURES)]

        # When / Then
        self.assertEqual([], validate_cli_view_model(valid))
        for case in invalid_cases:
            errors = validate_cli_view_model(case["data"])
            self.assertIn(require_string(self, case["expected_error"], "expected_error"), errors)

    def test_validate_entrypoint_when_run_against_cli_view_model_fixtures(self) -> None:
        # Given
        script = CONTRACTS_DIR / "validate.py"

        # When
        result = subprocess.run([sys.executable, str(script)], cwd=ROOT, capture_output=True, check=False, text=True)

        # Then
        self.assertEqual(0, result.returncode, msg=f"stdout={result.stdout}\nstderr={result.stderr}")
        report = require_object(self, json.loads(result.stdout), "validation report")
        self.assertEqual(True, report["ok"])
        rows = require_sequence(self, report["results"], "results")
        actual_by_fixture = {
            require_string(self, require_object(self, row, "row")["fixture"], "row.fixture"): require_string(self, require_object(self, row, "row")["actual"], "row.actual")
            for row in rows
        }
        self.assertEqual("accepted", actual_by_fixture["cli_view_model/success_full.json"])
        self.assertEqual("accepted", actual_by_fixture["cli_view_model/success_fact_conflict_narrowed.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_action_enum.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_forbidden_field.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_lifecycle_state.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_missing_training_disclaimer.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_next_action_generate_report.json"])
        self.assertEqual("rejected", actual_by_fixture["cli_view_model/invalid_source_ref_missing_summary.json"])


if __name__ == "__main__":
    unittest.main()
