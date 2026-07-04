from __future__ import annotations

import json
import subprocess
import sys
import unittest
from collections.abc import Sequence
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias

from superinterviewer.contracts.review_result_validate import validate_review_result


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CONTRACTS_DIR: Final = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures" / "review_result"

REVIEW_RESULT_FIELDS: Final = {
    "schema_version",
    "review_id",
    "draft_id",
    "task_id",
    "session_id",
    "reviewer_agent_id",
    "decision",
    "issues",
    "required_changes",
    "policy_checks",
    "accepted_draft_hash",
    "audit_summary",
    "created_at",
}
POLICY_CHECK_FIELDS: Final = [
    "schema_valid",
    "source_refs_valid",
    "privacy_valid",
    "state_valid",
    "domain_scope_valid",
    "no_hidden_chain_of_thought",
]
DECISIONS: Final = ["accepted", "retryable_error", "blocking_error"]
VALID_FIXTURES: Final = {"accepted.json", "retryable_error.json", "blocking_error.json"}
INVALID_FIXTURES: Final = {
    "invalid_decision_rejected.json",
    "missing_policy_no_hidden_chain_of_thought.json",
    "accepted_null_hash.json",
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


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case unreachable:
            test_case.fail(f"{label} must be a string, got {type(unreachable).__name__}")


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        match item:
            case str() as text:
                texts.append(text)
            case unreachable:
                test_case.fail(f"{label}[{index}] must be a string, got {type(unreachable).__name__}")
    return texts


class ReviewResultSchemaShapeTests(unittest.TestCase):
    def test_review_result_schema_root_when_loaded_directly_describes_review_result(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "review_result.schema.json"), "review_result.schema")

        # When
        properties = require_object(self, schema["properties"], "root.properties")

        # Then
        self.assertEqual(REVIEW_RESULT_FIELDS, set(require_string_list(self, schema["required"], "root.required")))
        self.assertNotIn("review_result", properties)
        self.assertIn("decision", properties)
        self.assertIn("policy_checks", properties)

    def test_review_result_fields_and_decision_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "review_result.schema.json"), "review_result.schema")

        # When
        properties = require_object(self, schema["properties"], "ReviewResult.properties")
        decision = require_object(self, properties["decision"], "decision")
        accepted_hash = require_object(self, properties["accepted_draft_hash"], "accepted_draft_hash")

        # Then
        self.assertEqual(REVIEW_RESULT_FIELDS, set(require_string_list(self, schema["required"], "required")))
        self.assertEqual("review_result.v1", require_object(self, properties["schema_version"], "schema_version")["const"])
        self.assertEqual(DECISIONS, require_string_list(self, decision["enum"], "decision.enum"))
        self.assertEqual(["string", "null"], require_string_list(self, accepted_hash["type"], "accepted_draft_hash.type"))
        for id_field in ["review_id", "draft_id", "task_id", "session_id"]:
            self.assertNotIn("pattern", require_object(self, properties[id_field], id_field))

    def test_policy_checks_and_accepted_hash_condition_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "review_result.schema.json"), "review_result.schema")

        # When
        defs = require_object(self, schema["$defs"], "$defs")
        policy_checks = require_object(self, defs["ReviewPolicyChecks"], "ReviewPolicyChecks")
        policy_properties = require_object(self, policy_checks["properties"], "ReviewPolicyChecks.properties")
        accepted_condition = require_object(self, require_sequence(self, schema["allOf"], "ReviewResult.allOf")[0], "accepted condition")

        # Then
        self.assertEqual(POLICY_CHECK_FIELDS, require_string_list(self, policy_checks["required"], "policy required"))
        self.assertEqual(False, policy_checks["additionalProperties"])
        for field in POLICY_CHECK_FIELDS:
            self.assertEqual("boolean", require_object(self, policy_properties[field], field)["type"])
        then_properties = require_object(self, require_object(self, accepted_condition["then"], "then")["properties"], "then.properties")
        self.assertEqual("string", require_object(self, then_properties["accepted_draft_hash"], "then.hash")["type"])

    def test_runtime_behavior_and_audit_summary_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "review_result.schema.json"), "review_result.schema")

        # When
        properties = require_object(self, schema["properties"], "ReviewResult.properties")
        behavior = require_object(self, schema["x-runtime-behavior"], "x-runtime-behavior")

        # Then
        self.assertIn("StateGuard", require_string(self, behavior["accepted"], "accepted behavior"))
        self.assertIn("最多触发 1 次有限重试", require_string(self, behavior["retryable_error"], "retryable behavior"))
        self.assertIn("不写事件", require_string(self, behavior["blocking_error"], "blocking behavior"))
        self.assertIn("不得包含隐藏思维链", require_string(self, require_object(self, properties["audit_summary"], "audit_summary")["description"], "audit summary description"))


class ReviewResultFixtureTests(unittest.TestCase):
    def test_valid_review_result_fixtures_when_loaded(self) -> None:
        # Given
        fixture_files = {path.name for path in FIXTURES_DIR.glob("*.json") if path.name in VALID_FIXTURES}

        # When
        accepted = require_object(self, load_json(FIXTURES_DIR / "accepted.json"), "accepted fixture")
        retryable = require_object(self, load_json(FIXTURES_DIR / "retryable_error.json"), "retryable fixture")
        blocking = require_object(self, load_json(FIXTURES_DIR / "blocking_error.json"), "blocking fixture")
        policy_checks = require_object(self, accepted["policy_checks"], "policy_checks")

        # Then
        self.assertEqual(VALID_FIXTURES, fixture_files)
        self.assertEqual("accepted", accepted["decision"])
        self.assertNotEqual("", require_string(self, accepted["accepted_draft_hash"], "accepted_draft_hash"))
        self.assertEqual([True] * len(POLICY_CHECK_FIELDS), [policy_checks[field] for field in POLICY_CHECK_FIELDS])
        self.assertEqual("retryable_error", retryable["decision"])
        self.assertIsNone(retryable["accepted_draft_hash"])
        self.assertEqual("blocking_error", blocking["decision"])
        self.assertIsNone(blocking["accepted_draft_hash"])

    def test_invalid_review_result_fixtures_when_loaded(self) -> None:
        # Given
        fixture_files = {path.name for path in FIXTURES_DIR.glob("*.json") if path.name not in VALID_FIXTURES}

        # When
        invalid_decision = require_object(self, load_json(FIXTURES_DIR / "invalid_decision_rejected.json"), "invalid decision")
        missing_policy = require_object(
            self,
            load_json(FIXTURES_DIR / "missing_policy_no_hidden_chain_of_thought.json"),
            "missing policy",
        )
        accepted_null_hash = require_object(self, load_json(FIXTURES_DIR / "accepted_null_hash.json"), "accepted null hash")

        # Then
        self.assertEqual(INVALID_FIXTURES, fixture_files)
        self.assertEqual("decision is not allowed", invalid_decision["expected_error"])
        self.assertEqual("policy_checks.no_hidden_chain_of_thought is required", missing_policy["expected_error"])
        self.assertEqual("accepted_draft_hash is required for accepted decision", accepted_null_hash["expected_error"])


class ReviewResultValidationEntrypointTests(unittest.TestCase):
    def test_validate_review_result_rejects_top_level_unknown_fields_when_commit_intent_is_present(self) -> None:
        # Given
        accepted = require_object(self, load_json(FIXTURES_DIR / "accepted.json"), "accepted fixture")
        forbidden_fields = ["event_type", "state_change", "next_state", "transition", "commit_intent"]

        for field in forbidden_fields:
            with self.subTest(field=field):
                payload: JsonObject = dict(accepted)
                payload[field] = "forbidden"

                # When
                errors = validate_review_result(payload)

                # Then
                self.assertIn(f"{field} is not allowed", errors)

    def test_validate_entrypoint_when_run_against_review_result_fixtures(self) -> None:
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
        self.assertEqual("accepted", actual_by_fixture["review_result/accepted.json"])
        self.assertEqual("accepted", actual_by_fixture["review_result/retryable_error.json"])
        self.assertEqual("accepted", actual_by_fixture["review_result/blocking_error.json"])
        self.assertEqual("rejected", actual_by_fixture["review_result/invalid_decision_rejected.json"])
        self.assertEqual("rejected", actual_by_fixture["review_result/missing_policy_no_hidden_chain_of_thought.json"])
        self.assertEqual("rejected", actual_by_fixture["review_result/accepted_null_hash.json"])


if __name__ == "__main__":
    unittest.main()
