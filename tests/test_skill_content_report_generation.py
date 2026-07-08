from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final, assert_never

from superinterviewer.contracts.skill_contract_validate import (
    SKILL_CONTRACT_FIELDS,
    validate_skill_contract,
)
from superinterviewer.skills.enforcement import SkillContractEnforcer
from superinterviewer.skills.loader import SkillLoader
from tests.test_skill_contract import JsonObject, JsonValue, require_object, require_sequence, require_string


ROOT: Final = Path(__file__).resolve().parents[1]
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "report_generation_v1"
REQUIREMENTS_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements"
FORBIDDEN_FIELDS: Final = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
    "lifecycle_state",
    "completed",
    "blocking_issue",
    "generated_event_id",
}
FORBIDDEN_JSON_TEXT: Final = (
    "\"next_state\"",
    "\"state_change\"",
    "\"transition\"",
    "\"commit_intent\"",
    "\"event_type\"",
    "\"lifecycle_state\"",
    "\"completed\"",
    "\"blocking_issue\"",
    "\"generated_event_id\"",
    "report.status",
)


@dataclass(slots=True)  # noqa: MUTABLE_OK
class AgentTask:
    """Mutable test double required by the existing enforcer protocol."""

    agent_id: str


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def content_schema() -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CONTENT_DIR / "output_schema.json"), "output_schema")


def contract() -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CONTENT_DIR / "contract.json"), "contract")


def draft(name: str) -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CONTENT_DIR / name), name)


def require_string_tuple(test_case: unittest.TestCase, value: JsonValue, label: str) -> tuple[str, ...]:
    strings: list[str] = []
    for item in require_sequence(test_case, value, label):
        match item:
            case str() as text:
                strings.append(text)
            case _:
                test_case.fail(f"{label} must contain only strings")
    return tuple(strings)


def assert_no_forbidden_fields(test_case: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            test_case.assertEqual(set(), FORBIDDEN_FIELDS & set(data))
            match data.get("report"):
                case dict() as report_data:
                    test_case.assertNotIn("status", report_data)
                case _:
                    pass
            for nested in data.values():
                assert_no_forbidden_fields(test_case, nested)
        case list() as items:
            for item in items:
                assert_no_forbidden_fields(test_case, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


def coverage_ids(test_case: unittest.TestCase, details: list[JsonValue]) -> set[str]:
    ids: set[str] = set()
    for item in details:
        row = require_object(test_case, item, "per_question_details[]")
        ids.add(require_string(test_case, row["coverage_id"], "coverage_id"))
    return ids


class ReportGenerationSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_report_placeholders_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{session_summary}",
            "{coverage_context}",
            "{feedback_records}",
            "{conflict_records}",
            "{sample_sufficiency_flags}",
            "{story_candidate_pool}",
        ):
            self.assertIn(placeholder, template)
        for required_text in (
            "总体评分",
            "考点覆盖",
            "薄弱项",
            "推荐复练方向",
            "下一次模拟建议",
            "可沉淀故事候选",
            "每题详细记录",
            "冲突记录",
            "样本不足标记",
            "pending_report",
            "blocking_issue=null",
            "完成点评的题目少于 3 道",
            "考点覆盖少于 2 个",
            "只能输出 `report.md` 草稿",
            "不能把会话转为 `completed`",
            "唯一报告草稿",
            "warnings",
        ):
            self.assertIn(required_text, template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_maps_report_payload_without_control_fields(self) -> None:
        # Given / When
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")
        mapping = require_object(self, schema["x-runtime_mapping"], "x-runtime_mapping")

        # Then
        self.assertEqual(
            {
                "report_id",
                "path",
                "summary",
                "sample_limitations",
                "per_question_details",
                "conflict_records",
                "story_candidates",
                "warnings",
                "source_refs",
            },
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertFalse({"lifecycle_state", "completed"} & set(properties))
        self.assertEqual("content.report_id -> report_generated.payload.report_id", mapping["report_id"])
        self.assertEqual("content.path -> report_generated.payload.path", mapping["path"])
        self.assertEqual(
            "content.sample_limitations -> report_generated.payload.sample_limitations",
            mapping["sample_limitations"],
        )
        self.assertEqual(
            "Runtime owns final report lifecycle side effects after reviewed report event",
            mapping["runtime_state_effect"],
        )
        assert_no_forbidden_fields(self, schema)

    def test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("report_generation_v1")
        reviewer_rows = require_sequence(self, loaded["reviewer_requirement"], "reviewer_requirement")
        report_requirement = require_object(self, load_json(REQUIREMENTS_DIR / "report.json"), "report")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual(["ReportAgent"], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("report", loaded["task_type"])
        self.assertEqual(
            content_schema(),
            require_object(
                self,
                require_object(self, loaded["output_schema"], "output_schema")["content_schema"],
                "content_schema",
            ),
        )
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))
        self.assertTrue(SkillContractEnforcer.check_allowed_agent(AgentTask("ReportAgent"), loaded).allowed)
        self.assertFalse(SkillContractEnforcer.check_allowed_agent(AgentTask("WriterAgent"), loaded).allowed)
        self.assertEqual(report_requirement, require_object(self, reviewer_rows[4], "reviewer_requirement[4]"))
        for condition in ("存在未解决事实冲突", "无来源追溯", "样本不足未标记"):
            self.assertIn(condition, require_sequence(self, loaded["blocking_conditions"], "blocking_conditions"))

    def test_success_example_when_checked_against_contract_is_allowed_and_sample_sufficient(self) -> None:
        # Given
        sample = draft("success_example.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())
        content = require_object(self, sample["content"], "content")
        details = list(require_sequence(self, content["per_question_details"], "per_question_details"))
        sample_limitations = require_object(self, content["sample_limitations"], "sample_limitations")

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("report_generation_v1", sample["skill_id"])
        self.assertEqual("report", sample["output_type"])
        self.assertEqual("report.md", content["path"])
        self.assertGreaterEqual(len(details), 3)
        self.assertGreaterEqual(len(coverage_ids(self, details)), 2)
        self.assertIs(sample_limitations["insufficient"], False)
        for item in details:
            row = require_object(self, item, "per_question_details[]")
            self.assertGreaterEqual(len(require_sequence(self, row["source_refs"], "source_refs")), 1)
        assert_no_forbidden_fields(self, sample)

    def test_unresolved_conflict_failure_example_marks_reviewer_blocking_condition(self) -> None:
        # Given
        sample = draft("failure_example_unresolved_conflict.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())
        content = require_object(self, sample["content"], "content")
        conflicts = require_sequence(self, content["conflict_records"], "conflict_records")
        warnings = require_string_tuple(self, content["warnings"], "warnings")

        # Then
        self.assertTrue(result.allowed)
        self.assertIn("存在未解决事实冲突", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn(
            "存在未解决事实冲突",
            require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"),
        )
        self.assertIn("发现未解决事实冲突", warnings)
        self.assertEqual("unresolved", require_object(self, conflicts[0], "conflict_records[0]")["resolution_status"])
        assert_no_forbidden_fields(self, sample)

    def test_sample_insufficient_failure_example_marks_reviewer_blocking_condition(self) -> None:
        # Given
        sample = draft("failure_example_sample_insufficient_unmarked.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())
        content = require_object(self, sample["content"], "content")
        details = list(require_sequence(self, content["per_question_details"], "per_question_details"))
        sample_limitations = require_object(self, content["sample_limitations"], "sample_limitations")

        # Then
        self.assertTrue(result.allowed)
        self.assertLess(len(details), 3)
        self.assertLess(len(coverage_ids(self, details)), 2)
        self.assertIs(sample_limitations["insufficient"], False)
        self.assertIn("样本不足未标记", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn(
            "样本不足未标记",
            require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"),
        )
        assert_no_forbidden_fields(self, sample)

    def test_all_json_documents_when_scanned_have_no_forbidden_control_keys(self) -> None:
        for path in sorted(CONTENT_DIR.glob("*.json")):
            with self.subTest(path=path.name):
                # Given
                text = path.read_text(encoding="utf-8")

                # When
                value = load_json(path)

                # Then
                for forbidden in FORBIDDEN_JSON_TEXT:
                    self.assertNotIn(forbidden, text)
                assert_no_forbidden_fields(self, value)


if __name__ == "__main__":
    unittest.main()
