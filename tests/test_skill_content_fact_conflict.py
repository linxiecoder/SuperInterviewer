from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Final, assert_never

from superinterviewer.contracts.skill_contract_validate import SKILL_CONTRACT_FIELDS, validate_skill_contract
from superinterviewer.skills.enforcement import SkillContractEnforcer
from superinterviewer.skills.loader import SkillLoader
from tests.test_skill_contract import JsonObject, JsonValue, require_object, require_sequence, require_string


ROOT: Final = Path(__file__).resolve().parents[1]
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "fact_conflict_v1"
REQUIREMENTS_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements"
FORBIDDEN_FIELDS: Final = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
    "blocking_issue",
}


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


def assert_no_forbidden_fields(test_case: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            test_case.assertEqual(set(), FORBIDDEN_FIELDS & set(data))
            for nested in data.values():
                assert_no_forbidden_fields(test_case, nested)
        case list() as items:
            for item in items:
                assert_no_forbidden_fields(test_case, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


class FactConflictSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_modes_placeholders_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{conflict_mode}",
            "{answer_text}",
            "{question_text}",
            "{resume_snippet}",
            "{job_snippet}",
            "{story_library_snippet}",
            "{session_history_snippet}",
            "{pending_conflict}",
            "{user_choice}",
        ):
            self.assertIn(placeholder, template)
        for required_text in (
            "conflict_mode = detect",
            "conflict_mode = resolve",
            "只能输出冲突项、证据、处理选项、影响说明",
            "绝不能设置或清理 `blocking_issue`",
            "简历和岗位材料永不被系统自动更新",
            "以简历为准",
            "以本次回答为准",
            "保留两者并标注场景差异",
            "暂不更新",
            "需先追问缺失信息，再做表达结构优化",
        ):
            self.assertIn(required_text, template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_maps_to_conflict_event_payloads_without_control_fields(self) -> None:
        # Given / When
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")
        conflict_mode = require_object(self, properties["conflict_mode"], "conflict_mode")
        resolution = require_object(self, properties["resolution"], "resolution")
        mapping = require_object(self, schema["x-runtime_mapping"], "x-runtime_mapping")

        # Then
        self.assertEqual(
            {"conflict_id", "conflict_mode", "conflicts", "resolution", "impact_summary", "source_refs"},
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertEqual(["detect", "resolve"], require_sequence(self, conflict_mode["enum"], "conflict_mode.enum"))
        self.assertEqual(["object", "null"], require_sequence(self, resolution["type"], "resolution.type"))
        self.assertEqual(
            "content.conflict_id -> conflict_detected.payload.conflict_id / conflict_resolved.payload.conflict_id",
            mapping["conflict_id"],
        )
        self.assertEqual(
            "Runtime owns blocking_issue side effects after reviewed conflict events",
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
        loaded = SkillLoader(registry_dir).load("fact_conflict_v1")
        reviewer_rows = require_sequence(self, loaded["reviewer_requirement"], "reviewer_requirement")
        conflict_requirement = require_object(self, load_json(REQUIREMENTS_DIR / "conflict.json"), "conflict")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual(["ConflictAgent"], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("conflict", loaded["task_type"])
        self.assertEqual(
            content_schema(),
            require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"),
        )
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))
        self.assertTrue(SkillContractEnforcer.check_allowed_agent(AgentTask("ConflictAgent"), loaded).allowed)
        self.assertFalse(SkillContractEnforcer.check_allowed_agent(AgentTask("WriterAgent"), loaded).allowed)
        self.assertEqual(conflict_requirement, require_object(self, reviewer_rows[2], "reviewer_requirement[2]"))
        for condition in ("无冲突证据", "处理选项无影响说明", "绕过 `blocking_issue`", "bypass_blocking_issue"):
            self.assertIn(condition, require_sequence(self, loaded["blocking_conditions"], "blocking_conditions"))

    def test_success_examples_when_checked_against_contract_are_allowed(self) -> None:
        for name, mode in (
            ("success_example_detect.json", "detect"),
            ("success_example_resolve.json", "resolve"),
        ):
            with self.subTest(name=name):
                # Given
                sample = draft(name)

                # When
                result = SkillContractEnforcer.check_output_schema(sample, contract())

                # Then
                self.assertTrue(result.allowed)
                self.assertEqual("fact_conflict_v1", sample["skill_id"])
                self.assertEqual("conflict", sample["output_type"])
                self.assertEqual(mode, require_object(self, sample["content"], "content")["conflict_mode"])
                assert_no_forbidden_fields(self, sample)

    def test_content_failure_example_when_checked_against_contract_is_retryable_error(self) -> None:
        # Given
        sample = draft("failure_example_missing_option_impact.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("output_schema_mismatch", result.reason)
        self.assertEqual("retryable_error", result.signal)
        self.assertIn("missing_option_impact", require_string(self, sample["audit_summary"], "audit_summary"))
        assert_no_forbidden_fields(self, sample)

    def test_policy_failure_example_marks_reviewer_blocking_condition_without_forbidden_fields(self) -> None:
        # Given
        sample = draft("failure_example_bypass_blocking_issue.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertTrue(result.allowed)
        self.assertIn("bypass_blocking_issue", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("bypass_blocking_issue", require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"))
        assert_no_forbidden_fields(self, sample)

    def test_all_json_documents_when_scanned_have_no_forbidden_control_keys(self) -> None:
        for path in sorted(CONTENT_DIR.glob("*.json")):
            with self.subTest(path=path.name):
                # Given / When
                value = load_json(path)

                # Then
                assert_no_forbidden_fields(self, value)


if __name__ == "__main__":
    unittest.main()
