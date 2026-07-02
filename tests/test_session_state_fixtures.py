from __future__ import annotations

import unittest

from tests.test_session_state_contract import (
    FIXTURES_DIR,
    load_json,
    require_object,
    require_sequence,
    require_string,
    validate_session_state,
)


class SessionStateValidFixtureTests(unittest.TestCase):
    def test_valid_session_state_fixtures_when_validated(self) -> None:
        fixture = require_object(self, load_json(FIXTURES_DIR / "session_state_valid.json"), "fixture")
        states = require_sequence(self, fixture["states"], "states")

        self.assertGreaterEqual(len(states), 2)
        state_pairs = {
            (
                require_string(self, require_object(self, state, "state")["lifecycle_state"], "state.lifecycle_state"),
                require_string(
                    self,
                    require_object(self, require_object(self, state, "state")["report"], "state.report")["status"],
                    "state.report.status",
                ),
            )
            for state in states
        }
        self.assertIn(("in_progress", "not_requested"), state_pairs)
        self.assertIn(("completed", "generated"), state_pairs)
        for state in states:
            self.assertEqual([], validate_session_state(state))


class SessionStateInvalidFixtureTests(unittest.TestCase):
    def test_invalid_session_state_fixtures_when_validated(self) -> None:
        fixture = require_object(self, load_json(FIXTURES_DIR / "session_state_invalid.json"), "fixture")
        cases = require_sequence(self, fixture["cases"], "cases")

        expected_case_names = {
            "lifecycle_state_cancelled",
            "completed_with_fact_conflict",
            "generated_report_without_completed_lifecycle",
            "blocking_issue_pending_review",
        }
        self.assertEqual(
            expected_case_names,
            {require_string(self, require_object(self, case, "case")["name"], "case.name") for case in cases},
        )
        for case_value in cases:
            case = require_object(self, case_value, "case")
            errors = validate_session_state(case["data"])
            case_name = require_string(self, case["name"], "case.name")
            expected_error = require_string(self, case["expected_error"], "case.expected_error")
            self.assertTrue(
                any(expected_error in error for error in errors),
                msg=f"{case_name} errors were {errors}",
            )


if __name__ == "__main__":
    unittest.main()
