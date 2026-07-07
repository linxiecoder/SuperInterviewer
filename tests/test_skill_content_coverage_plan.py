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
CONTENT_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "skill_content" / "coverage_plan_v1"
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


class CoveragePlanSkillContentTests(unittest.TestCase):
    def test_prompt_template_when_loaded_contains_required_placeholders_and_boundaries(self) -> None:
        # Given / When
        template = (CONTENT_DIR / "prompt_template.md").read_text(encoding="utf-8")

        # Then
        for placeholder in ("{resume_snippet}", "{job_snippet}", "{persona_id}"):
            self.assertIn(placeholder, template)
        self.assertIn("至少 3 个后端/服务端工程考点", template)
        self.assertIn("不得脱离后端/服务端软件工程岗位语境", template)
        self.assertIn("Runtime", template)
        self.assertNotIn("PLACEHOLDER_ONLY", template)

    def test_output_schema_when_loaded_aligns_to_session_coverage_fields(self) -> None:
        # Given / When
        schema = content_schema()
        coverage = require_object(self, require_object(self, schema["properties"], "properties")["coverage"], "coverage")
        item = require_object(self, coverage["items"], "coverage.items")

        # Then
        self.assertEqual(["coverage"], require_sequence(self, schema["required"], "required"))
        self.assertEqual(3, coverage["minItems"])
        self.assertEqual(6, coverage["maxItems"])
        self.assertEqual(
            {"coverage_id", "name", "weight", "status", "rationale", "evidence_refs"},
            set(require_sequence(self, item["required"], "coverage.required")),
        )
        properties = require_object(self, item["properties"], "coverage.properties")
        self.assertEqual(["new"], require_sequence(self, require_object(self, properties["status"], "status")["enum"], "status.enum"))
        evidence_refs = require_object(self, properties["evidence_refs"], "evidence_refs")
        evidence_ref = require_object(self, evidence_refs["items"], "evidence_refs.items")
        evidence_ref_properties = require_object(self, evidence_ref["properties"], "evidence_ref.properties")
        source_type = require_object(self, evidence_ref_properties["source_type"], "source_type")
        self.assertIn("resume", require_sequence(self, source_type["enum"], "source_type.enum"))

    def test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract(self) -> None:
        # Given
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        registry_dir = Path(temp.name)
        shutil.copy(CONTENT_DIR / "contract.json", registry_dir / "contract.json")

        # When
        loaded = SkillLoader(registry_dir).load("coverage_plan_v1")

        # Then
        self.assertEqual("skill_contract.v1", loaded["version"])
        self.assertEqual(["PlannerAgent"], require_sequence(self, loaded["allowed_agents"], "allowed_agents"))
        self.assertEqual(content_schema(), require_object(self, require_object(self, loaded["output_schema"], "output_schema")["content_schema"], "content_schema"))
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(loaded))
        self.assertEqual([], validate_skill_contract(loaded))

    def test_success_example_when_checked_against_contract_is_allowed(self) -> None:
        # Given
        sample = draft("success_example.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertTrue(result.allowed)
        self.assertEqual("coverage_plan_v1", sample["skill_id"])
        self.assertEqual("coverage_plan", sample["output_type"])
        assert_no_forbidden_fields(self, sample)

    def test_missing_source_refs_example_when_checked_against_contract_is_retryable_error(self) -> None:
        # Given
        sample = draft("failure_example_missing_source_refs.json")

        # When
        result = SkillContractEnforcer.check_output_schema(sample, contract())

        # Then
        self.assertFalse(result.allowed)
        self.assertEqual("output_schema_mismatch", result.reason)
        self.assertEqual("retryable_error", result.signal)
        self.assertIn("missing_source_refs", require_string(self, sample["audit_summary"], "audit_summary"))
        assert_no_forbidden_fields(self, sample)

    def test_out_of_domain_example_when_loaded_marks_reviewer_blocking_condition(self) -> None:
        # Given / When
        sample = draft("failure_example_out_of_domain.json")

        # Then
        self.assertIn("domain_scope_invalid", require_string(self, sample["audit_summary"], "audit_summary"))
        self.assertIn("domain_scope_invalid", require_sequence(self, contract()["blocking_conditions"], "blocking_conditions"))
        assert_no_forbidden_fields(self, sample)


if __name__ == "__main__":
    unittest.main()
