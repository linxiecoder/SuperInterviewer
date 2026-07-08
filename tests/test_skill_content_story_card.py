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
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "story_card_v1"
REQUIREMENTS_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements"
FORBIDDEN_FIELDS: Final = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
    "confirmed_by",
    "confirmed_at",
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


def require_unreviewed_true(test_case: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            if "unreviewed" in data:
                test_case.assertIs(data["unreviewed"], True)
            for nested in data.values():
                require_unreviewed_true(test_case, nested)
        case list() as items:
            for item in items:
                require_unreviewed_true(test_case, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


class StoryCardSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_modes_placeholders_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{answer_excerpt_pool}",
            "{project_profile_context}",
            "{existing_story_cards}",
            "{story_mode}",
        ):
            self.assertIn(placeholder, template)
        for required_text in (
            "story_mode = new",
            "story_mode = merge",
            "综合评分 >= 3.5/5",
            "来源必须精确到会话 ID 和题目编号",
            "项目档案 + 故事主题 = 一张主故事卡片",
            "unreviewed 必须始终为 true",
            "故事卡片草稿、合并建议",
            "不写可信故事视图，默认 unreviewed",
            "事实冲突未处理",
            "不得继续生成故事卡片正文",
        ):
            self.assertIn(required_text, template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_maps_story_events_and_locks_unreviewed_true(self) -> None:
        # Given / When
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")
        mapping = require_object(self, schema["x-runtime_mapping"], "x-runtime_mapping")
        story_card = require_object(self, properties["story_card_draft"], "story_card_draft")
        merge_info = require_object(self, properties["merge_info"], "merge_info")

        # Then
        self.assertEqual(
            {"candidate_id", "story_mode", "source_session_id", "question_id", "warnings", "source_refs"},
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertEqual("content.candidate_id -> story_candidate_added.payload.candidate_id", mapping["candidate_id"])
        self.assertEqual("content.source_session_id -> story_candidate_added.payload.source_session_id", mapping["source_session_id"])
        self.assertEqual("content.question_id -> story_candidate_added.payload.question_id", mapping["question_id"])
        self.assertEqual("content.story_card_draft.card_id -> story_card_upserted.payload.card_id", mapping["card_id"])
        self.assertEqual("content.story_card_draft.unreviewed -> story_card_upserted.payload.unreviewed=true", mapping["unreviewed"])
        self.assertEqual([True], require_sequence(self, require_object(self, require_object(self, story_card["properties"], "story_card.properties")["unreviewed"], "story_card.unreviewed")["enum"], "story_card.unreviewed.enum"))
        self.assertEqual([True], require_sequence(self, require_object(self, require_object(self, merge_info["properties"], "merge_info.properties")["unreviewed"], "merge_info.unreviewed")["enum"], "merge_info.unreviewed.enum"))
        assert_no_forbidden_fields(self, schema)

    def test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("story_card_v1")
        reviewer_rows = require_sequence(self, loaded["reviewer_requirement"], "reviewer_requirement")
        story_card_requirement = require_object(self, load_json(REQUIREMENTS_DIR / "story_card.json"), "story_card")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual([ "StoryAgent" ], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("story_card", loaded["task_type"])
        self.assertEqual(content_schema(), require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"))
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))
        self.assertTrue(SkillContractEnforcer.check_allowed_agent(AgentTask("StoryAgent"), loaded).allowed)
        self.assertFalse(SkillContractEnforcer.check_allowed_agent(AgentTask("ReportAgent"), loaded).allowed)
        self.assertEqual(story_card_requirement, require_object(self, reviewer_rows[5], "reviewer_requirement[5]"))
        for condition in ("未标记 `unreviewed`", "无来源会话和题号", "事实冲突未处理"):
            self.assertIn(condition, require_sequence(self, loaded["blocking_conditions"], "blocking_conditions"))

    def test_success_examples_when_checked_against_contract_are_allowed_and_unreviewed(self) -> None:
        for name, mode in (
            ("success_example_new.json", "new"),
            ("success_example_merge.json", "merge"),
        ):
            with self.subTest(name=name):
                # Given
                sample = draft(name)

                # When
                result = SkillContractEnforcer.check_output_schema(sample, contract())
                content = require_object(self, sample["content"], "content")
                source_refs = require_sequence(self, content["source_refs"], "source_refs")

                # Then
                self.assertTrue(result.allowed)
                self.assertEqual("story_card_v1", sample["skill_id"])
                self.assertEqual("story_card", sample["output_type"])
                self.assertEqual(mode, content["story_mode"])
                self.assertGreaterEqual(len(source_refs), 2)
                require_unreviewed_true(self, sample)
                assert_no_forbidden_fields(self, sample)

    def test_failure_example_when_unreviewed_missing_is_rejected_and_marks_blockers(self) -> None:
        # Given
        sample = draft("failure_example_unreviewed_missing.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())
        content = require_object(self, sample["content"], "content")
        story_card = require_object(self, content["story_card_draft"], "story_card_draft")

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("output_schema_mismatch", result.reason)
        self.assertNotIn("unreviewed", story_card)
        self.assertEqual([], require_sequence(self, content["source_refs"], "source_refs"))
        self.assertIn("未标记 `unreviewed`", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("无来源会话和题号", require_string(self, sample["audit_summary"], "audit_summary"))
        assert_no_forbidden_fields(self, sample)

    def test_all_json_documents_when_scanned_have_no_forbidden_fields_or_unreviewed_false(self) -> None:
        for path in sorted(CONTENT_DIR.glob("*.json")):
            with self.subTest(path=path.name):
                # Given
                text = path.read_text(encoding="utf-8")

                # When
                value = load_json(path)

                # Then
                self.assertNotIn('"unreviewed": false', text)
                self.assertNotIn('"unreviewed":false', text)
                assert_no_forbidden_fields(self, value)


if __name__ == "__main__":
    unittest.main()
