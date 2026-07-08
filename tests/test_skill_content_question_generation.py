from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from typing import Final, assert_never

from superinterviewer.contracts.skill_contract_validate import SKILL_CONTRACT_FIELDS, validate_skill_contract
from superinterviewer.skills.enforcement import SkillContractEnforcer
from superinterviewer.skills.loader import SkillLoader
from tests.test_skill_contract import JsonObject, JsonValue, require_object, require_sequence, require_string


ROOT: Final = Path(__file__).resolve().parents[1]
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "question_generation_v1"
FORBIDDEN_FIELDS: Final = {"next_state", "state_change", "transition", "commit_intent", "event_type"}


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


def source_type_enum(schema: JsonObject) -> list[str]:
    properties = require_object(unittest.TestCase(), schema["properties"], "properties")
    source_refs = require_object(unittest.TestCase(), properties["source_refs"], "source_refs")
    item = require_object(unittest.TestCase(), source_refs["items"], "source_refs.items")
    item_properties = require_object(unittest.TestCase(), item["properties"], "source_refs.items.properties")
    source_type = require_object(unittest.TestCase(), item_properties["source_type"], "source_type")
    return [require_string(unittest.TestCase(), item, "source_type.enum[]") for item in require_sequence(unittest.TestCase(), source_type["enum"], "source_type.enum")]


class QuestionGenerationSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_required_modes_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{resume_snippet}",
            "{job_snippet}",
            "{coverage_context}",
            "{question_mode}",
            "{current_question}",
            "{current_answer}",
        ):
            self.assertIn(placeholder, template)
        self.assertIn("initial", template)
        self.assertIn("follow_up", template)
        self.assertIn("禁止输出：故事库主动引用", template)
        self.assertIn("每次只能输出一个问题或一个追问", template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_aligns_to_question_contracts(self) -> None:
        # Given / When
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")

        # Then
        self.assertEqual(
            {"question_id", "coverage_id", "coverage_name", "question_text", "rationale", "source_refs"},
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertIn("question_text", properties)
        self.assertNotIn("question", properties)
        self.assertEqual("content.question_text -> question_created.payload.question", schema["x-runtime_mapping"])
        self.assertEqual(["resume", "job", "answer"], source_type_enum(schema))
        self.assertNotIn("story_card", source_type_enum(schema))
        assert_no_forbidden_fields(self, schema)

    def test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("question_generation_v1")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual(["WriterAgent"], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("question", loaded["task_type"])
        self.assertEqual(content_schema(), require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"))
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))

    def test_success_examples_when_checked_against_contract_are_allowed(self) -> None:
        for name in ("success_example_initial.json", "success_example_follow_up.json"):
            with self.subTest(name=name):
                # Given
                sample = draft(name)

                # When
                result = SkillContractEnforcer.check_output_schema(sample, contract())

                # Then
                self.assertTrue(result.allowed)
                self.assertEqual("question_generation_v1", sample["skill_id"])
                self.assertEqual("question", sample["output_type"])
                assert_no_forbidden_fields(self, sample)

    def test_story_library_reference_example_when_loaded_marks_schema_and_reviewer_rejection(self) -> None:
        # Given / When
        sample = draft("failure_example_story_library_reference.json")
        content = require_object(self, sample["content"], "content")
        refs = require_sequence(self, content["source_refs"], "content.source_refs")
        first_ref = require_object(self, refs[0], "content.source_refs[0]")

        # Then
        self.assertEqual("story_card", first_ref["source_type"])
        self.assertNotIn("story_card", source_type_enum(content_schema()))
        self.assertIn("story_library_reference", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("story_library_reference", require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"))
        assert_no_forbidden_fields(self, sample)

    def test_no_coverage_example_when_loaded_marks_schema_and_reviewer_rejection(self) -> None:
        # Given / When
        sample = draft("failure_example_no_coverage.json")
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")
        coverage_id = require_object(self, properties["coverage_id"], "coverage_id")

        # Then
        self.assertEqual(1, coverage_id["minLength"])
        self.assertEqual("", require_object(self, sample["content"], "content")["coverage_id"])
        self.assertIn("missing_coverage", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("missing_coverage", require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"))
        assert_no_forbidden_fields(self, sample)


if __name__ == "__main__":
    unittest.main()
