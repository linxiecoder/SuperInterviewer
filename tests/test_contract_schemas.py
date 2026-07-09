from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR = CONTRACTS_DIR / "fixtures"
STORY_PATH = (
    ROOT
    / "_bmad-output"
    / "implementation-artifacts"
    / "stories"
    / "0-1-common-types-and-command-contracts.md"
)
SOURCE_TYPES = {
    "resume",
    "job",
    "session",
    "question",
    "answer",
    "feedback",
    "report",
    "story_card",
    "tool_result",
}
PRIVACY_CLASSES = {"public", "private", "sensitive"}
CONFIDENCE_LEVELS = {"high", "medium", "low"}
RAW_INTENTS = {
    "create_session",
    "submit_answer",
    "ask_follow_up",
    "select_coverage",
    "menu",
    "done",
    "exit",
    "resolve_conflict",
    "generate_report",
}
RAW_COMMAND_FORBIDDEN_FIELDS = {"event_type", "state_change", "lifecycle_state"}
COMMAND_ROLE_BY_INTENT = {
    "create_session": "create_session_candidate",
    "submit_answer": "submit_answer_candidate",
    "ask_follow_up": "question_request_candidate",
    "select_coverage": "question_request_candidate",
    "menu": "read_only_menu",
    "done": "finish_intent",
    "exit": "exit_or_resume_display",
    "resolve_conflict": "conflict_resolution_candidate",
    "generate_report": "report_request_candidate",
}
SESSION_COMMAND_FORBIDDEN_FIELDS = {
    "state_decision",
    "allowed",
    "next_state",
    "transition",
}


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _validate_common_types(data) -> list[str]:
    errors: list[str] = []
    source_ref = data.get("source_ref") if isinstance(data, dict) else None
    if not isinstance(source_ref, dict):
        errors.append("source_ref is required")
        return errors

    for field in ["source_type", "source_id", "path", "span", "summary"]:
        if field not in source_ref:
            errors.append(f"source_ref.{field} is required")

    if source_ref.get("source_type") not in SOURCE_TYPES:
        errors.append("source_ref.source_type is not allowed")
    if data.get("privacy_class") not in PRIVACY_CLASSES:
        errors.append("privacy_class is not allowed")
    if data.get("confidence") not in CONFIDENCE_LEVELS:
        errors.append("confidence is not allowed")
    return errors


def _validate_raw_command(data) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["raw_command must be an object"]

    if data.get("intent") not in RAW_INTENTS:
        errors.append("intent is not allowed")
    for field in RAW_COMMAND_FORBIDDEN_FIELDS:
        if field in data:
            errors.append(f"{field} is forbidden")
    return errors


def _validate_session_command(data) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["session_command must be an object"]

    raw_intent = data.get("raw_intent")
    command_role = data.get("command_role")
    if raw_intent not in COMMAND_ROLE_BY_INTENT:
        errors.append("raw_intent is not allowed")
    elif command_role != COMMAND_ROLE_BY_INTENT[raw_intent]:
        errors.append("command_role does not match raw_intent")

    for field in SESSION_COMMAND_FORBIDDEN_FIELDS:
        if field in data:
            errors.append(f"{field} is forbidden")
    return errors


class CommonTypesSchemaTests(unittest.TestCase):
    def test_source_ref_privacy_and_confidence_contracts_when_schema_loaded(self) -> None:
        schema = load_json(CONTRACTS_DIR / "common_types.schema.json")

        source_ref = schema["$defs"]["SourceRef"]
        self.assertEqual(
            {
                "source_type",
                "source_id",
                "path",
                "span",
                "summary",
            },
            set(source_ref["required"]),
        )
        self.assertEqual(
            [
                "resume",
                "job",
                "session",
                "question",
                "answer",
                "feedback",
                "report",
                "story_card",
                "tool_result",
            ],
            source_ref["properties"]["source_type"]["enum"],
        )
        self.assertEqual(["start", "end"], source_ref["properties"]["span"]["required"])
        self.assertEqual(
            ["public", "private", "sensitive"],
            schema["$defs"]["PrivacyClass"]["enum"],
        )
        self.assertEqual(
            ["high", "medium", "low"],
            schema["$defs"]["Confidence"]["enum"],
        )


class CommonTypesFixtureTests(unittest.TestCase):
    def test_common_types_valid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "common_types_valid.json")

        self.assertEqual([], _validate_common_types(fixture))

    def test_common_types_invalid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "common_types_invalid.json")

        for case in fixture["cases"]:
            errors = _validate_common_types(case["data"])
            self.assertTrue(
                any(case["expected_error"] in error for error in errors),
                msg=f"{case['name']} errors were {errors}",
            )


class CommandSchemaTests(unittest.TestCase):
    def test_raw_and_session_command_contracts_when_schema_loaded(self) -> None:
        schema = load_json(CONTRACTS_DIR / "command.schema.json")

        raw_command = schema["$defs"]["RawCommand"]
        session_command = schema["$defs"]["SessionCommand"]

        self.assertEqual(
            [
                "create_session",
                "submit_answer",
                "menu",
                "done",
                "exit",
                "resolve_conflict",
                "generate_report",
                "ask_follow_up",
                "select_coverage",
            ],
            raw_command["properties"]["intent"]["enum"],
        )
        self.assertNotIn("event_type", raw_command["properties"])
        self.assertNotIn("state_change", raw_command["properties"])
        self.assertNotIn("lifecycle_state", raw_command["properties"])

        self.assertEqual(
            [
                "create_session_candidate",
                "submit_answer_candidate",
                "read_only_menu",
                "finish_intent",
                "exit_or_resume_display",
                "conflict_resolution_candidate",
                "report_request_candidate",
                "question_request_candidate",
            ],
            session_command["properties"]["command_role"]["enum"],
        )
        self.assertNotIn("state_decision", session_command["properties"])
        self.assertNotIn("allowed", session_command["properties"])
        self.assertNotIn("next_state", session_command["properties"])
        self.assertNotIn("transition", session_command["properties"])
        self.assertEqual(
            {
                "create_session": "create_session_candidate",
                "submit_answer": "submit_answer_candidate",
                "ask_follow_up": "question_request_candidate",
                "select_coverage": "question_request_candidate",
                "menu": "read_only_menu",
                "done": "finish_intent",
                "exit": "exit_or_resume_display",
                "resolve_conflict": "conflict_resolution_candidate",
                "generate_report": "report_request_candidate",
            },
            schema["x-raw-intent-to-command-role"],
        )


class ValidatorStubDocumentationTests(unittest.TestCase):
    def test_validator_stub_when_schemas_loaded(self) -> None:
        for schema_name in ["common_types.schema.json", "command.schema.json"]:
            schema = load_json(CONTRACTS_DIR / schema_name)
            stub = schema["x-validator-stub"]

            self.assertEqual("validate_contract_payload", stub["entrypoint"])
            self.assertEqual("dict payload plus contract name", stub["input"])
            self.assertEqual("valid boolean plus field-level error reasons", stub["output"])
            self.assertEqual("Python standard library first; jsonschema only if already available", stub["dependency_policy"])
            self.assertEqual("contract validation only; no Runtime state or flow decision", stub["scope_boundary"])


class StoryTraceabilityDocumentationTests(unittest.TestCase):
    def test_naming_traceability_statement_when_story_notes_loaded(self) -> None:
        story = STORY_PATH.read_text(encoding="utf-8")

        self.assertIn("### 命名可追溯声明", story)
        self.assertIn("RawCommand", story)
        self.assertIn("SessionCommand", story)
        self.assertIn("首次工程化命名", story)
        self.assertIn("不是源文档直接给出的既定契约", story)


class RawCommandFixtureTests(unittest.TestCase):
    def test_raw_command_valid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "raw_command_valid.json")

        self.assertEqual(
            RAW_INTENTS,
            {command["intent"] for command in fixture["commands"]},
        )
        for command in fixture["commands"]:
            self.assertEqual([], _validate_raw_command(command))

    def test_raw_command_invalid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "raw_command_invalid.json")

        for case in fixture["cases"]:
            errors = _validate_raw_command(case["data"])
            self.assertTrue(
                any(case["expected_error"] in error for error in errors),
                msg=f"{case['name']} errors were {errors}",
            )


class SessionCommandFixtureTests(unittest.TestCase):
    def test_session_command_valid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "session_command_valid.json")

        self.assertEqual(
            COMMAND_ROLE_BY_INTENT,
            {
                command["raw_intent"]: command["command_role"]
                for command in fixture["commands"]
            },
        )
        for command in fixture["commands"]:
            self.assertEqual([], _validate_session_command(command))

    def test_session_command_invalid_fixture_when_validated(self) -> None:
        fixture = load_json(FIXTURES_DIR / "session_command_invalid.json")

        for case in fixture["cases"]:
            errors = _validate_session_command(case["data"])
            self.assertTrue(
                any(case["expected_error"] in error for error in errors),
                msg=f"{case['name']} errors were {errors}",
            )


if __name__ == "__main__":
    unittest.main()
