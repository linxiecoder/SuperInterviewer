from __future__ import annotations

import os
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from superinterviewer.runtime.state_guard import (
    StateDecision,
    StateGuard,
    StateGuardConfigError,
)
from tests.test_session_state_contract import (
    FIXTURES_DIR,
    JsonValue,
    load_json,
    require_object,
    require_sequence,
    require_string,
    validate_session_state,
)


@dataclass(frozen=True, slots=True)
class Command:
    command_role: str


@dataclass(frozen=True, slots=True)
class State:
    lifecycle_state: str
    blocking_issue: str | None
    last_event_id: str | None = None
    last_sequence: int = 0


ALL_LIFECYCLE_STATES: Final = ("in_progress", "pending_report", "completed")
ALL_BLOCKING_ISSUES: Final = (None, "fact_conflict")


def require_optional_string(
    test_case: unittest.TestCase,
    value: JsonValue,
    label: str,
) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    test_case.fail(f"{label} must be a string or null")


def state_from_fixture(test_case: unittest.TestCase, value: JsonValue) -> State:
    data = require_object(test_case, value, "state")
    return State(
        lifecycle_state=require_string(
            test_case,
            data["lifecycle_state"],
            "state.lifecycle_state",
        ),
        blocking_issue=require_optional_string(
            test_case,
            data["blocking_issue"],
            "state.blocking_issue",
        ),
    )


def load_phase_issue_006_state(test_case: unittest.TestCase) -> State:
    fixture = require_object(
        test_case,
        load_json(FIXTURES_DIR / "session_state_valid.json"),
        "fixture",
    )
    states = require_sequence(test_case, fixture["states"], "states")
    for state_value in states:
        state = state_from_fixture(test_case, state_value)
        if (
            state.lifecycle_state == "in_progress"
            and state.blocking_issue == "fact_conflict"
        ):
            test_case.assertEqual([], validate_session_state(state_value))
            return state
    test_case.fail("PHASE-ISSUE-006 fixture is missing")


class StateGuardContractTests(unittest.TestCase):
    def test_state_decision_values_when_enum_loaded(self) -> None:
        # Given / When / Then
        self.assertEqual(
            {"Allowed", "Blocked", "ReadOnly"},
            {decision.value for decision in StateDecision},
        )

    def test_invalid_state_fields_when_evaluated(self) -> None:
        # Given
        command = Command(command_role="submit_answer_candidate")
        cases = (
            State(lifecycle_state="archived", blocking_issue=None),
            State(lifecycle_state="in_progress", blocking_issue="pending_review"),
        )

        for state in cases:
            with self.subTest(state=state):
                # When / Then
                with self.assertRaises(StateGuardConfigError):
                    StateGuard.evaluate(command, state)

    def test_readonly_roles_when_valid_state_changes(self) -> None:
        for lifecycle_state in ALL_LIFECYCLE_STATES:
            for blocking_issue in ALL_BLOCKING_ISSUES:
                state = State(
                    lifecycle_state=lifecycle_state,
                    blocking_issue=blocking_issue,
                )
                with self.subTest(state=state, command_role="read_only_menu"):
                    self.assertIs(StateDecision.READ_ONLY, StateGuard.evaluate(Command("read_only_menu"), state))
                expected_exit = StateDecision.ALLOWED if lifecycle_state == "in_progress" else StateDecision.READ_ONLY
                with self.subTest(state=state, command_role="exit_or_resume_display"):
                    self.assertIs(expected_exit, StateGuard.evaluate(Command("exit_or_resume_display"), state))

    def test_fact_conflict_blocks_progress_and_report_when_fixture_loaded(self) -> None:
        # Given
        state = load_phase_issue_006_state(self)

        cases = (
            ("submit_answer_candidate", StateDecision.BLOCKED),
            ("finish_intent", StateDecision.BLOCKED),
            ("question_request_candidate", StateDecision.BLOCKED),
            ("report_request_candidate", StateDecision.BLOCKED),
            ("conflict_resolution_candidate", StateDecision.ALLOWED),
        )
        for command_role, expected in cases:
            with self.subTest(command_role=command_role):
                # When
                decision = StateGuard.evaluate(Command(command_role), state)

                # Then
                self.assertIs(expected, decision)

    def test_report_request_when_lifecycle_changes(self) -> None:
        cases = (
            (State("in_progress", None), StateDecision.BLOCKED),
            (State("pending_report", None), StateDecision.ALLOWED),
            (State("completed", None), StateDecision.BLOCKED),
        )
        for state, expected in cases:
            with self.subTest(state=state):
                # Given / When
                decision = StateGuard.evaluate(
                    Command("report_request_candidate"),
                    state,
                )

                # Then
                self.assertIs(expected, decision)

    def test_mutating_command_roles_when_no_blocker(self) -> None:
        # Given
        state = State(lifecycle_state="in_progress", blocking_issue=None)

        cases = (
            "create_session_candidate",
            "submit_answer_candidate",
            "finish_intent",
            "conflict_resolution_candidate",
            "question_request_candidate",
        )
        for command_role in cases:
            with self.subTest(command_role=command_role):
                # When
                decision = StateGuard.evaluate(Command(command_role), state)

                # Then
                self.assertIs(StateDecision.ALLOWED, decision)

    def test_evaluate_when_called_twice_has_no_filesystem_side_effects(self) -> None:
        # Given
        command = Command(command_role="submit_answer_candidate")
        state = State(lifecycle_state="in_progress", blocking_issue=None)
        original_cwd = Path.cwd()

        with tempfile.TemporaryDirectory() as workspace:
            os.chdir(workspace)
            try:
                # When
                first = StateGuard.evaluate(command, state)
                second = StateGuard.evaluate(command, state)

                # Then
                self.assertIs(first, second)
                self.assertFalse((Path(workspace) / "events.jsonl").exists())
                self.assertFalse((Path(workspace) / "state.json").exists())
            finally:
                os.chdir(original_cwd)


if __name__ == "__main__":
    unittest.main()
