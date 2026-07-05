from __future__ import annotations

import json
import unittest
from pathlib import Path

from superinterviewer.runtime.command_router import (
    CommandRouterError,
    JsonObject,
    JsonValue,
    RawCommand,
    SessionCommand,
    route_command,
)


ROOT_DIR = Path(__file__).resolve().parents[1]
FIXTURES_DIR = ROOT_DIR / "superinterviewer" / "contracts" / "fixtures"
FLOW_DECISION_FIELDS = {"state_decision", "allowed", "next_state", "transition"}


def load_fixture(name: str) -> JsonObject:
    with (FIXTURES_DIR / name).open("r", encoding="utf-8") as handle:
        fixture = json.load(handle)
    match fixture:
        case dict() as fixture_object:
            return fixture_object
        case _:
            raise AssertionError(f"{name} fixture must be an object")


def require_command_values(name: str) -> list[JsonValue]:
    commands = load_fixture(name).get("commands")
    match commands:
        case list() as values:
            return values
        case _:
            raise AssertionError(f"{name}.commands must be a list")


def require_string(value: JsonValue | None, label: str) -> str:
    match value:
        case str() as text:
            return text
        case _:
            raise AssertionError(f"{label} must be a string")


def require_json_object(value: JsonValue | None, label: str) -> JsonObject:
    match value:
        case dict() as data:
            return data
        case _:
            raise AssertionError(f"{label} must be an object")


def raw_commands_from_fixture(name: str) -> list[RawCommand]:
    return [
        require_json_object(value, f"{name}.commands[{index}]")
        for index, value in enumerate(require_command_values(name))
    ]


def session_commands_from_fixture(name: str) -> list[SessionCommand]:
    commands: list[SessionCommand] = []
    for index, value in enumerate(require_command_values(name)):
        data = require_json_object(value, f"{name}.commands[{index}]")
        command: SessionCommand = {
            "raw_text": require_string(data.get("raw_text"), "raw_text"),
            "raw_intent": require_string(data.get("raw_intent"), "raw_intent"),
            "command_role": require_string(data.get("command_role"), "command_role"),
        }
        if "normalized_payload" in data:
            command["normalized_payload"] = require_json_object(
                data["normalized_payload"],
                "normalized_payload",
            )
        commands.append(command)
    return commands


def repo_file_set() -> set[str]:
    ignored_parts = {".git", "__pycache__"}
    return {
        str(path.relative_to(ROOT_DIR))
        for path in ROOT_DIR.rglob("*")
        if path.is_file() and ignored_parts.isdisjoint(path.parts)
    }


class CommandRouterMappingTests(unittest.TestCase):
    def test_create_session_fixtures_use_persona_id_payload_key(self) -> None:
        # Given
        raw_payload = require_json_object(
            raw_commands_from_fixture("raw_command_valid.json")[0].get("payload"),
            "raw_command_valid.commands[0].payload",
        )
        session_payload = require_json_object(
            session_commands_from_fixture("session_command_valid.json")[0].get(
                "normalized_payload"
            ),
            "session_command_valid.commands[0].normalized_payload",
        )

        # When / Then
        for payload in (raw_payload, session_payload):
            self.assertIn("persona_id", payload)
            self.assertNotIn("persona", payload)

    def test_session_commands_when_valid_raw_commands_routed(self) -> None:
        # Given
        raw_commands = raw_commands_from_fixture("raw_command_valid.json")
        expected_commands = session_commands_from_fixture("session_command_valid.json")

        # When
        routed_commands = [route_command(command) for command in raw_commands]

        # Then
        self.assertEqual(expected_commands, routed_commands)
        for command in routed_commands:
            self.assertTrue(FLOW_DECISION_FIELDS.isdisjoint(set(command)))

    def test_answer_text_is_preserved_when_multiline_answer_routed(self) -> None:
        # Given
        answer_text = "Line one.\n\nLine two with  spaces.  "
        raw_command: RawCommand = {
            "raw_text": answer_text,
            "intent": "submit_answer",
            "payload": {"answer_text": answer_text},
        }

        # When
        routed = route_command(raw_command)

        # Then
        payload = routed.get("normalized_payload")
        match payload:
            case dict() as normalized_payload:
                self.assertEqual(answer_text, normalized_payload["answer_text"])
            case _:
                self.fail("normalized_payload must be present")

    def test_same_command_output_when_routed_twice(self) -> None:
        # Given
        raw_command: RawCommand = {
            "raw_text": "resume-001 job-001 backend",
            "intent": "create_session",
            "payload": {
                "resume_id": "resume-001",
                "job_id": "job-001",
                "persona_id": "backend",
            },
        }

        # When
        first = route_command(raw_command)
        second = route_command(raw_command)

        # Then
        self.assertEqual(first, second)

    def test_no_files_created_when_command_routed(self) -> None:
        # Given
        before = repo_file_set()
        raw_command: RawCommand = {"raw_text": "/menu", "intent": "menu"}

        # When
        route_command(raw_command)

        # Then
        self.assertEqual(before, repo_file_set())


class CommandRouterRejectionTests(unittest.TestCase):
    def test_error_when_intent_is_unknown(self) -> None:
        # Given
        raw_command: RawCommand = {"raw_text": "???", "intent": "unknown_intent"}

        # When / Then
        with self.assertRaisesRegex(CommandRouterError, "unsupported intent"):
            route_command(raw_command)

    def test_error_when_forbidden_state_field_is_present(self) -> None:
        # Given
        raw_command: RawCommand = {
            "raw_text": "/menu",
            "intent": "menu",
            "event_type": "answer_submitted",
        }

        # When / Then
        with self.assertRaisesRegex(CommandRouterError, "event_type"):
            route_command(raw_command)

    def test_error_when_state_change_field_is_present(self) -> None:
        # Given
        raw_command: RawCommand = {
            "raw_text": "/done",
            "intent": "done",
            "state_change": {"lifecycle_state": "completed"},
        }

        # When / Then
        with self.assertRaisesRegex(CommandRouterError, "state_change"):
            route_command(raw_command)


if __name__ == "__main__":
    unittest.main()
