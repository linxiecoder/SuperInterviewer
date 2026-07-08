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
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "backend_feedback_v1"
FORBIDDEN_FIELDS: Final = {
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
    "coverage_status",
    "coverage_progress",
    "coverage_status_update",
}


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


class BackendFeedbackSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_scoring_evidence_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in (
            "{question_text}",
            "{answer_text}",
            "{coverage_context}",
            "{resume_snippet}",
            "{job_snippet}",
        ):
            self.assertIn(placeholder, template)
        for required_text in (
            "技术深度（权重 30%）",
            "架构设计（权重 25%）",
            "复杂问题解决（权重 20%）",
            "工程化交付（权重 15%）",
            "业务判断与影响力（权重 10%）",
            "本评分用于训练改进，不代表真实招聘评价",
            "不得输出任何考点状态更新",
            "不得保存或输出任何隐藏思维链",
            "2 分钟口语化参考回答",
            "30 秒压缩版",
        ):
            self.assertIn(required_text, template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_maps_to_feedback_generated_payload(self) -> None:
        # Given / When
        schema = content_schema()
        properties = require_object(self, schema["properties"], "properties")
        dimensions = require_object(self, properties["dimensions"], "dimensions")
        dimension = require_object(self, dimensions["items"], "dimensions.items")
        dimension_properties = require_object(self, dimension["properties"], "dimension.properties")
        source_refs = require_object(self, properties["source_refs"], "source_refs")
        source_ref = require_object(self, source_refs["items"], "source_refs.items")
        source_ref_properties = require_object(self, source_ref["properties"], "source_refs.properties")
        mapping = require_object(self, schema["x-runtime_mapping"], "x-runtime_mapping")

        # Then
        self.assertEqual(
            {
                "feedback_id",
                "answer_id",
                "dimensions",
                "overall_score",
                "disclaimer",
                "reference_answer",
                "source_refs",
            },
            set(require_sequence(self, schema["required"], "required")),
        )
        self.assertEqual(5, dimensions["minItems"])
        self.assertEqual(5, dimensions["maxItems"])
        self.assertEqual(
            ["技术深度", "架构设计", "复杂问题解决", "工程化交付", "业务判断与影响力"],
            require_sequence(self, require_object(self, dimension_properties["name"], "name")["enum"], "name.enum"),
        )
        self.assertEqual(0.1, require_object(self, properties["overall_score"], "overall_score")["multipleOf"])
        self.assertEqual(
            ["question", "answer", "resume", "job"],
            require_sequence(
                self,
                require_object(self, source_ref_properties["source_type"], "source_type")["enum"],
                "source_type.enum",
            ),
        )
        self.assertEqual("content.overall_score -> feedback_generated.payload.score", mapping["score"])
        self.assertEqual(
            "content.dimensions[].rationale + content.source_refs -> feedback_generated.payload.evidence",
            mapping["evidence"],
        )
        self.assertEqual(
            "Runtime derives feedback_generated.payload.next_actions from content.dimensions[].improvement",
            mapping["next_actions"],
        )
        assert_no_forbidden_fields(self, schema)

    def test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("backend_feedback_v1")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual([ "EvaluatorAgent" ], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual("feedback", loaded["task_type"])
        self.assertEqual(
            content_schema(),
            require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"),
        )
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))
        self.assertIn("no_evidence", require_sequence(self, loaded["blocking_conditions"], "blocking_conditions"))
        self.assertIn(
            "hidden_chain_of_thought",
            require_sequence(self, loaded["blocking_conditions"], "blocking_conditions"),
        )

    def test_success_example_when_checked_against_contract_is_allowed(self) -> None:
        # Given
        sample = draft("success_example.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("backend_feedback_v1", sample["skill_id"])
        self.assertEqual("feedback", sample["output_type"])
        self.assertEqual(
            "本评分用于训练改进，不代表真实招聘评价",
            require_object(self, sample["content"], "content")["disclaimer"],
        )
        assert_no_forbidden_fields(self, sample)

    def test_no_evidence_example_when_checked_against_contract_is_retryable_error(self) -> None:
        # Given
        sample = draft("failure_example_no_evidence.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("output_schema_mismatch", result.reason)
        self.assertEqual("retryable_error", result.signal)
        self.assertIn("no_evidence", require_string(self, sample["audit_summary"], "audit_summary"))
        assert_no_forbidden_fields(self, sample)

    def test_out_of_scope_scoring_example_marks_reviewer_blocking_condition(self) -> None:
        # Given
        sample = draft("failure_example_out_of_scope_scoring.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertTrue(result.allowed)
        self.assertIn("out_of_scope_scoring", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("out_of_scope_scoring", require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"))
        self.assertIn("前端框架", json.dumps(sample, ensure_ascii=False))
        assert_no_forbidden_fields(self, sample)


if __name__ == "__main__":
    unittest.main()
