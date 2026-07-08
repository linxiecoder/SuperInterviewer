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
from tests.test_skill_contract import (
    JsonObject,
    JsonValue,
    require_object,
    require_sequence,
    require_string,
    require_string_list,
)


ROOT: Final = Path(__file__).resolve().parents[1]
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "review_contract_v1"
REQUIREMENTS_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements"
POLICY_CHECK_FIELDS: Final = {
    "schema_valid",
    "source_refs_valid",
    "privacy_valid",
    "state_valid",
    "domain_scope_valid",
    "no_hidden_chain_of_thought",
}
FORBIDDEN_FIELDS: Final = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
}
REVIEWED_OUTPUT_TYPES: Final = ("question", "feedback", "conflict", "next_actions", "report", "story_card")


@dataclass(slots=True)  # noqa: MUTABLE_OK
class AgentTask:
    """Mutable test double required by the existing enforcer protocol."""

    agent_id: str


def load_json(path: Path) -> JsonValue:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def output_schema() -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CONTENT_DIR / "output_schema.json"), "output_schema")


def contract() -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CONTENT_DIR / "contract.json"), "contract")


def review_result(name: str) -> JsonObject:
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


def wrapped_content(sample: JsonObject) -> JsonObject:
    return {"content": sample}


class ReviewContractSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_review_boundaries_and_all_blockers(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{output_type}",
            "{draft_content}",
            "{skill_output_schema}",
            "{source_refs}",
            "{current_lifecycle_state}",
            "{current_blocking_issue}",
        ):
            self.assertIn(placeholder, template)
        for required_text in (
            "只能输出 ReviewResult",
            "不能提交事件",
            "不能写状态",
            "不接收 hidden chain-of-thought",
            "question：无考点归属 / 无出题理由 / 主动引用故事库",
            "feedback：无证据引用 / 岗位范围外评分 / 保存隐藏思维链",
            "conflict：无冲突证据 / 处理选项无影响说明 / 绕过 `blocking_issue`",
            "next_actions：与当前 `lifecycle_state` 不匹配",
            "report：存在未解决事实冲突 / 无来源追溯 / 样本不足未标记",
            "story_card：未标记 `unreviewed` / 无来源会话和题号 / 事实冲突未处理",
        ):
            self.assertIn(required_text, template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_maps_to_review_result_payload(self) -> None:
        # Given / When
        schema = output_schema()
        properties = require_object(self, schema["properties"], "properties")
        decision = require_object(self, properties["decision"], "decision")
        policy_checks = require_object(self, properties["policy_checks"], "policy_checks")

        # Then
        self.assertEqual(
            {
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
            },
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertEqual(["accepted", "retryable_error", "blocking_error"], require_sequence(self, decision["enum"], "decision.enum"))
        self.assertEqual(POLICY_CHECK_FIELDS, set(require_sequence(self, policy_checks["required"], "policy_checks.required")))
        assert_no_forbidden_fields(self, schema)

    def test_contract_when_loaded_aligns_with_skill_loader_and_reviewer_requirements(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("review_contract_v1")
        reviewer_rows = require_sequence(self, loaded["reviewer_requirement"], "reviewer_requirement")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual(["ReviewerAgent"], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("review", loaded["task_type"])
        self.assertEqual(
            output_schema(),
            require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"),
        )
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))
        self.assertTrue(SkillContractEnforcer.check_allowed_agent(AgentTask("ReviewerAgent"), loaded).allowed)
        self.assertFalse(SkillContractEnforcer.check_allowed_agent(AgentTask("WriterAgent"), loaded).allowed)
        for index, output_type in enumerate(REVIEWED_OUTPUT_TYPES):
            row = require_object(self, reviewer_rows[index], f"reviewer_requirement[{index}]")
            requirement = require_object(self, load_json(REQUIREMENTS_DIR / f"{output_type}.json"), output_type)
            self.assertEqual(requirement, row)

    def test_success_example_when_checked_against_contract_is_accepted(self) -> None:
        # Given
        sample = review_result("success_example_feedback_accepted.json")

        # When
        result = SkillContractEnforcer.check_output_schema(wrapped_content(sample), contract())
        policy_checks = require_object(self, sample["policy_checks"], "policy_checks")

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("review_result.v1", sample["schema_version"])
        self.assertEqual("accepted", sample["decision"])
        self.assertEqual(set(), {field for field, value in policy_checks.items() if value is not True})
        self.assertIsNotNone(sample["accepted_draft_hash"])
        assert_no_forbidden_fields(self, sample)

    def test_story_card_failure_example_marks_blocking_error_and_schema_policy_failure(self) -> None:
        # Given
        sample = review_result("failure_example_story_card_unreviewed_missing.json")

        # When
        result = SkillContractEnforcer.check_output_schema(wrapped_content(sample), contract())
        policy_checks = require_object(self, sample["policy_checks"], "policy_checks")

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("blocking_error", sample["decision"])
        self.assertIs(policy_checks["schema_valid"], False)
        self.assertIn("未标记 `unreviewed`", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIsNone(sample["accepted_draft_hash"])
        assert_no_forbidden_fields(self, sample)

    def test_report_failure_example_marks_unresolved_conflict_blocking_error(self) -> None:
        # Given
        sample = review_result("failure_example_report_unresolved_conflict.json")

        # When
        result = SkillContractEnforcer.check_output_schema(wrapped_content(sample), contract())
        policy_checks = require_object(self, sample["policy_checks"], "policy_checks")

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("blocking_error", sample["decision"])
        self.assertIs(policy_checks["state_valid"], False)
        self.assertIn("存在未解决事实冲突", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIsNone(sample["accepted_draft_hash"])
        assert_no_forbidden_fields(self, sample)


if __name__ == "__main__":
    unittest.main()
