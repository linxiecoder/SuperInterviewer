from __future__ import annotations

import json
import unittest
from collections.abc import Sequence
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CONTRACTS_DIR: Final = ROOT / "superinterviewer" / "contracts"
FIXTURES_DIR: Final = CONTRACTS_DIR / "fixtures" / "skill_contract"

SKILL_CONTRACT_FIELDS: Final = {
    "skill_id",
    "version",
    "task_type",
    "input_schema",
    "output_schema",
    "prompt_template",
    "allowed_agents",
    "tool_policy",
    "privacy_policy",
    "reviewer_requirement",
    "source_ref_policy",
    "blocking_conditions",
}
BUILT_IN_SKILL_IDS: Final = [
    "coverage_plan_v1",
    "question_generation_v1",
    "backend_feedback_v1",
    "fact_conflict_v1",
    "report_generation_v1",
    "story_card_v1",
    "review_contract_v1",
]
REVIEWER_OUTPUT_TYPES: Final = [
    "question",
    "feedback",
    "conflict",
    "next_actions",
    "report",
    "story_card",
    "tool_result",
]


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


def require_string_list(test_case: unittest.TestCase, value: JsonValue, label: str) -> list[str]:
    texts: list[str] = []
    for index, item in enumerate(require_sequence(test_case, value, label)):
        match item:
            case str() as text:
                texts.append(text)
            case unreachable:
                test_case.fail(f"{label}[{index}] must be a string, got {type(unreachable).__name__}")
    return texts


def require_string(test_case: unittest.TestCase, value: JsonValue, label: str) -> str:
    match value:
        case str() as text:
            return text
        case unreachable:
            test_case.fail(f"{label} must be a string, got {type(unreachable).__name__}")


class SkillContractSchemaShapeTests(unittest.TestCase):
    def test_top_level_fields_and_builtin_skill_ids_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "skill_contract.schema.json"), "skill_contract.schema")

        # When
        properties = require_object(self, schema["properties"], "SkillContract.properties")

        # Then
        self.assertEqual(SKILL_CONTRACT_FIELDS, set(require_string_list(self, schema["required"], "required")))
        skill_id = require_object(self, properties["skill_id"], "skill_id")
        self.assertEqual(BUILT_IN_SKILL_IDS, require_string_list(self, skill_id["enum"], "skill_id.enum"))
        self.assertEqual("skill_contract.v1", require_object(self, properties["version"], "version")["const"])
        self.assertIn("Contract Layer", require_string(self, schema["description"], "description"))
        self.assertIn("不执行、不存储、不控制流程", require_string(self, schema["x-control-boundary"], "x-control-boundary"))

    def test_input_and_output_schema_skeletons_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "skill_contract.schema.json"), "skill_contract.schema")
        defs = require_object(self, schema["$defs"], "$defs")

        # When
        input_schema = require_object(self, defs["SkillInputSchema"], "SkillInputSchema")
        output_schema = require_object(self, defs["SkillOutputSchema"], "SkillOutputSchema")

        # Then
        self.assertEqual(
            {"agent_task", "context_pack", "required_source_refs", "privacy_scope"},
            set(require_string_list(self, input_schema["required"], "SkillInputSchema.required")),
        )
        self.assertEqual(
            {"output_type", "content_schema"},
            set(require_string_list(self, output_schema["required"], "SkillOutputSchema.required")),
        )
        self.assertEqual(
            "agent_draft.schema.json#/properties/content",
            require_object(self, require_object(self, output_schema["properties"], "output.properties")["content_schema"], "content_schema")["x-contracts"],
        )

    def test_reviewer_tool_privacy_and_source_ref_policies_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(CONTRACTS_DIR / "skill_contract.schema.json"), "skill_contract.schema")
        defs = require_object(self, schema["$defs"], "$defs")

        # When
        reviewer_requirement = require_object(self, defs["ReviewerRequirement"], "ReviewerRequirement")
        tool_policy = require_object(self, defs["ToolPolicy"], "ToolPolicy")
        privacy_policy = require_object(self, defs["PrivacyPolicy"], "PrivacyPolicy")
        source_ref_policy = require_object(self, defs["SourceRefPolicy"], "SourceRefPolicy")

        # Then
        reviewer_properties = require_object(self, reviewer_requirement["properties"], "ReviewerRequirement.properties")
        self.assertEqual(REVIEWER_OUTPUT_TYPES, require_string_list(self, require_object(self, reviewer_properties["output_type"], "output_type")["enum"], "output_type.enum"))
        self.assertEqual(
            {"output_type", "requires_reviewer", "blocking_conditions"},
            set(require_string_list(self, reviewer_requirement["required"], "ReviewerRequirement.required")),
        )
        self.assertEqual(
            {
                "state_guard_required",
                "allow_write_operations",
                "read_write_separation",
                "source_refs_required",
                "redact_sensitive_logs",
                "remote_mcp_enabled",
                "treat_tool_output_as_untrusted",
            },
            set(require_object(self, tool_policy["properties"], "ToolPolicy.properties")),
        )
        self.assertEqual(
            {
                "store_hidden_chain_of_thought",
                "redact_sensitive_text",
                "audit_summary_allowed_fields",
                "remote_mcp_enabled",
            },
            set(require_object(self, privacy_policy["properties"], "PrivacyPolicy.properties")),
        )
        self.assertEqual(
            {
                "agent_generated_content_requires_source_refs",
                "raw_input_events_exempt",
                "requirements_by_output_type",
            },
            set(require_object(self, source_ref_policy["properties"], "SourceRefPolicy.properties")),
        )


if __name__ == "__main__":
    unittest.main()
