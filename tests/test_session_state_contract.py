from __future__ import annotations

import json
import unittest
from collections.abc import Sequence
from pathlib import Path
from typing import Final, TypeAlias


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CONTRACTS_DIR: Final = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures"

SESSION_STATE_FIELDS: Final = set("schema_version session_id lifecycle_state blocking_issue resume_id job_id persona_id current_question_id coverage question_order answer_status next_actions conflict_resolution report story_deposit last_event_id last_sequence updated_at".split())
COVERAGE_FIELDS: Final = set("coverage_id name weight status evidence_refs".split())
LIFECYCLE_STATES: Final = ["in_progress", "pending_report", "completed"]
BLOCKING_ISSUES: Final = [None, "fact_conflict"]
COVERAGE_STATUSES: Final = ["new", "in_progress", "covered", "weak"]
REPORT_STATUSES: Final = ["not_requested", "pending", "generated"]
COVERAGE_STATUS_MEANINGS: Final = {"new": "未开始", "in_progress": "进行中", "covered": "基本达标", "weak": "需加强"}
CONSISTENCY_RULES: Final = set("completed_requires_blocking_issue_null generated_report_requires_completed generated_event_id_is_report_idempotency_marker last_sequence_matches_events_jsonl_tail".split())


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def as_object(value: JsonValue) -> JsonObject | None:
    match value:
        case dict():
            return value
        case _:
            return None


def as_sequence(value: JsonValue) -> Sequence[JsonValue] | None:
    match value:
        case list():
            return value
        case _:
            return None


def require_object(test_case: unittest.TestCase, value: JsonValue, label: str) -> JsonObject:
    data = as_object(value)
    if data is None:
        test_case.fail(f"{label} must be an object")
    return data


def require_sequence(test_case: unittest.TestCase, value: JsonValue, label: str) -> Sequence[JsonValue]:
    data = as_sequence(value)
    if data is None:
        test_case.fail(f"{label} must be a list")
    return data


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case _:
            test_case.fail(f"{label} must be a string")


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        match item:
            case str() as text:
                texts.append(text)
            case _:
                test_case.fail(f"{label}[{index}] must be a string")
    return texts


def validate_session_state(state: JsonValue) -> list[str]:
    data = as_object(state)
    if data is None:
        return ["state must be an object"]

    errors: list[str] = []
    for field in sorted(SESSION_STATE_FIELDS):
        if field not in data:
            errors.append(f"{field} is required")

    if data.get("schema_version") != "session_state.v1":
        errors.append("schema_version must be session_state.v1")
    if data.get("lifecycle_state") not in LIFECYCLE_STATES:
        errors.append("lifecycle_state is not allowed")
    if data.get("blocking_issue") not in BLOCKING_ISSUES:
        errors.append("blocking_issue is not allowed")

    coverage = as_sequence(data.get("coverage"))
    if coverage is None:
        errors.append("coverage must be a list")
    else:
        for index, item in enumerate(coverage):
            coverage_item = as_object(item)
            if coverage_item is None:
                errors.append(f"coverage[{index}] must be an object")
                continue
            for field in sorted(COVERAGE_FIELDS):
                if field not in coverage_item:
                    errors.append(f"coverage[{index}].{field} is required")
            if coverage_item.get("status") not in COVERAGE_STATUSES:
                errors.append("coverage.status is not allowed")

    report = as_object(data.get("report"))
    if report is None:
        errors.append("report must be an object")
    else:
        if report.get("status") not in ["not_requested", "pending", "generated"]:
            errors.append("report.status is not allowed")
        if report.get("status") == "generated" and data.get("lifecycle_state") != "completed":
            errors.append("report.status generated requires lifecycle_state completed")

    if data.get("lifecycle_state") == "completed" and data.get("blocking_issue") is not None:
        errors.append("completed requires blocking_issue null")

    return errors


class SessionStateSchemaShapeTests(unittest.TestCase):
    def test_top_level_and_nested_fields_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")
        properties = require_object(self, schema["properties"], "properties")

        self.assertEqual(SESSION_STATE_FIELDS, set(require_string_list(self, schema["required"], "required")))
        self.assertEqual(
            "session_state.v1",
            require_object(self, properties["schema_version"], "schema_version")["const"],
        )

        coverage = require_object(self, properties["coverage"], "coverage")
        coverage_item = require_object(self, coverage["items"], "coverage.items")
        coverage_properties = require_object(self, coverage_item["properties"], "coverage.properties")
        self.assertEqual(COVERAGE_FIELDS, set(require_string_list(self, coverage_item["required"], "coverage.required")))
        self.assertEqual(
            "common_types.schema.json#/$defs/SourceRef",
            require_object(self, require_object(self, coverage_properties["evidence_refs"], "evidence_refs")["items"], "evidence_refs.items")["$ref"],
        )
        defs = as_object(schema.get("$defs"))
        if defs is not None:
            self.assertNotIn("SourceRef", defs)

        answer_status = require_object(self, properties["answer_status"], "answer_status")
        self.assertEqual(
            ["last_answer_id", "pending_feedback_answer_id", "answer_records"],
            require_string_list(self, answer_status["required"], "answer_status.required"),
        )

        report = require_object(self, properties["report"], "report")
        self.assertEqual(
            ["status", "path", "generated_event_id"],
            require_string_list(self, report["required"], "report.required"),
        )
        report_properties = require_object(self, report["properties"], "report.properties")
        self.assertEqual(REPORT_STATUSES, require_string_list(self, require_object(self, report_properties["status"], "report.status")["enum"], "report.status.enum"))

        story_deposit = require_object(self, properties["story_deposit"], "story_deposit")
        self.assertEqual(
            ["candidate_count", "unreviewed_card_count"],
            require_string_list(self, story_deposit["required"], "story_deposit.required"),
        )


class SessionStateEnumTests(unittest.TestCase):
    def test_lifecycle_and_blocking_issue_enums_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")
        properties = require_object(self, schema["properties"], "properties")

        self.assertEqual(
            LIFECYCLE_STATES,
            require_string_list(
                self,
                require_object(self, properties["lifecycle_state"], "lifecycle_state")["enum"],
                "lifecycle_state.enum",
            ),
        )
        self.assertEqual(
            BLOCKING_ISSUES,
            list(
                require_sequence(
                    self,
                    require_object(self, properties["blocking_issue"], "blocking_issue")["enum"],
                    "blocking_issue.enum",
                ),
            ),
        )
        self.assertIn("不是第四种 lifecycle_state", require_string(self, schema["x-blocking-issue-rule"], "x-blocking-issue-rule"))


class CoverageStatusSchemaTests(unittest.TestCase):
    def test_coverage_status_enum_and_meanings_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")
        properties = require_object(self, schema["properties"], "properties")
        coverage = require_object(self, properties["coverage"], "coverage")
        coverage_item = require_object(self, coverage["items"], "coverage.items")
        coverage_properties = require_object(self, coverage_item["properties"], "coverage.properties")
        status = require_object(self, coverage_properties["status"], "coverage.status")

        self.assertEqual(
            COVERAGE_STATUSES,
            require_string_list(self, status["enum"], "coverage.status.enum"),
        )
        self.assertEqual(COVERAGE_STATUS_MEANINGS, schema["x-coverage-status-meanings"])


class SessionStateConsistencyRuleTests(unittest.TestCase):
    def test_cross_field_consistency_rules_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")
        rules = require_object(self, schema["x-state-consistency-rules"], "x-state-consistency-rules")

        self.assertEqual(CONSISTENCY_RULES, set(rules))
        self.assertIn(
            "blocking_issue 必须为 null",
            require_string(self, rules["completed_requires_blocking_issue_null"], "completed_requires_blocking_issue_null"),
        )
        self.assertIn(
            "lifecycle_state 必须为 completed",
            require_string(self, rules["generated_report_requires_completed"], "generated_report_requires_completed"),
        )
        self.assertIn(
            "幂等标记",
            require_string(self, rules["generated_event_id_is_report_idempotency_marker"], "generated_event_id_is_report_idempotency_marker"),
        )
        self.assertIn(
            "events.jsonl 最后一条事件的 sequence",
            require_string(self, rules["last_sequence_matches_events_jsonl_tail"], "last_sequence_matches_events_jsonl_tail"),
        )


class SessionStateTransitionRuleTests(unittest.TestCase):
    def test_transition_and_blocking_priority_rules_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")

        transition_rule = require_string(self, schema["x-lifecycle-transition-rule"], "x-lifecycle-transition-rule")
        blocking_rule = require_string(self, schema["x-blocking-priority-rule"], "x-blocking-priority-rule")
        scope_boundary = require_string(self, schema["x-transition-scope-boundary"], "x-transition-scope-boundary")

        self.assertIn("in_progress -> pending_report -> completed", transition_rule)
        self.assertIn("单向迁移", transition_rule)
        self.assertIn("继续模拟", blocking_rule)
        self.assertIn("报告生成", blocking_rule)
        self.assertIn("受影响故事卡片保存", blocking_rule)
        self.assertIn("只声明规则", scope_boundary)


class SessionStateValidatorStubDocumentationTests(unittest.TestCase):
    def test_validator_stub_when_schema_loaded(self) -> None:
        schema = require_object(self, load_json(CONTRACTS_DIR / "state.schema.json"), "schema")
        stub = require_object(self, schema["x-validator-stub"], "x-validator-stub")

        self.assertEqual("validate_session_state_payload", stub["entrypoint"])
        self.assertEqual("dict state（状态字典）", stub["input"])
        self.assertEqual("valid boolean（是否有效）加 field-level error reasons（字段级错误原因）", stub["output"])
        self.assertEqual("本 Story 只使用 Python standard library（标准库）", stub["dependency_policy"])
        enum_checks = require_string_list(self, stub["enum_checks"], "enum_checks")
        self.assertIn("lifecycle_state", enum_checks)
        self.assertIn("blocking_issue", enum_checks)
        self.assertIn("coverage[].status", enum_checks)
        self.assertEqual(CONSISTENCY_RULES, set(require_string_list(self, stub["consistency_checks"], "consistency_checks")))
        self.assertIn("不执行 Runtime flow decision", require_string(self, stub["scope_boundary"], "scope_boundary"))


if __name__ == "__main__":
    unittest.main()
