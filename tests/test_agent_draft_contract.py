from __future__ import annotations

import unittest

from tests.agent_draft_contract_helpers import (
    AGENT_DRAFT_FIELDS,
    AGENT_DRAFT_SCHEMA,
    AGENT_IDS,
    FIXTURES_DIR,
    FORBIDDEN_FIELDS,
    OUTPUT_TYPES,
    load_json,
    require_object,
    require_sequence,
    require_string,
    require_string_list,
    validate_agent_draft,
)


class AgentDraftSchemaShapeTests(unittest.TestCase):
    def test_required_fields_and_schema_version_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        properties = require_object(self, schema["properties"], "properties")

        # Then
        self.assertEqual(AGENT_DRAFT_FIELDS, set(require_string_list(self, schema["required"], "required")))
        self.assertEqual(
            "agent_draft.v1",
            require_object(self, properties["schema_version"], "schema_version")["const"],
        )

    def test_agent_id_and_output_type_enums_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        properties = require_object(self, schema["properties"], "properties")

        # Then
        self.assertEqual(
            AGENT_IDS,
            require_string_list(self, require_object(self, properties["agent_id"], "agent_id")["enum"], "agent_id.enum"),
        )
        self.assertEqual(
            OUTPUT_TYPES,
            require_string_list(
                self,
                require_object(self, properties["output_type"], "output_type")["enum"],
                "output_type.enum",
            ),
        )

    def test_common_type_references_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        properties = require_object(self, schema["properties"], "properties")
        source_refs = require_object(self, properties["source_refs"], "source_refs")
        confidence = require_object(self, properties["confidence"], "confidence")

        # Then
        self.assertEqual(
            "common_types.schema.json#/$defs/SourceRef",
            require_object(self, source_refs["items"], "source_refs.items")["$ref"],
        )
        self.assertEqual("common_types.schema.json#/$defs/Confidence", confidence["$ref"])
        self.assertNotIn("$defs", schema)

    def test_forbidden_field_rule_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        forbidden_fields = require_string_list(self, schema["x-forbidden-fields"], "x-forbidden-fields")
        runtime_rule = require_string(self, schema["x-forbidden-field-runtime-rule"], "x-forbidden-field-runtime-rule")

        # Then
        self.assertEqual(FORBIDDEN_FIELDS, forbidden_fields)
        self.assertIn("blocking_error", runtime_rule)
        self.assertIn("不写事件", runtime_rule)
        self.assertEqual("top_level_and_content_recursive", schema["x-forbidden-field-scope"])

    def test_source_refs_and_audit_summary_rules_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        properties = require_object(self, schema["properties"], "properties")
        source_refs = require_object(self, properties["source_refs"], "source_refs")
        source_refs_rule = require_string(self, schema["x-source-refs-rule"], "x-source-refs-rule")
        audit_rule = require_string(self, schema["x-audit-summary-privacy-rule"], "x-audit-summary-privacy-rule")

        # Then
        self.assertEqual(1, source_refs["minItems"])
        self.assertIn("SkillContract", source_refs_rule)
        self.assertIn("warnings", source_refs_rule)
        self.assertIn("hidden chain-of-thought", audit_rule)
        self.assertIn("隐藏思维链", audit_rule)

    def test_content_placeholder_rule_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        properties = require_object(self, schema["properties"], "properties")
        content = require_object(self, properties["content"], "content")
        rule = require_string(self, schema["x-content-contract-rule"], "x-content-contract-rule")

        # Then
        self.assertEqual("object", content["type"])
        self.assertNotIn("properties", content)
        self.assertIn("SkillContract.output_schema", rule)
        self.assertIn("本 Story 不定义", rule)

    def test_validator_stub_when_schema_loaded(self) -> None:
        # Given
        schema = require_object(self, load_json(AGENT_DRAFT_SCHEMA), "schema")

        # When
        stub = require_object(self, schema["x-validator-stub"], "x-validator-stub")

        # Then
        self.assertEqual("validate_agent_draft_payload", stub["entrypoint"])
        self.assertEqual("dict agent_draft（智能体草稿字典）", stub["input"])
        self.assertEqual("valid boolean（是否有效）加 field-level error reasons（字段级错误原因）", stub["output"])
        self.assertEqual("本 Story 只使用 Python standard library（标准库）", stub["dependency_policy"])
        self.assertEqual(["agent_id", "output_type"], require_string_list(self, stub["enum_checks"], "enum_checks"))
        self.assertEqual(
            FORBIDDEN_FIELDS,
            require_string_list(self, stub["forbidden_field_checks"], "forbidden_field_checks"),
        )
        self.assertEqual(
            ["agent_id_to_output_type"],
            require_string_list(self, stub["semantic_recommendation_checks"], "semantic_recommendation_checks"),
        )
        self.assertIn("不执行 Runtime flow decision", require_string(self, stub["scope_boundary"], "scope_boundary"))


class AgentDraftValidFixtureTests(unittest.TestCase):
    def test_valid_fixtures_when_validated(self) -> None:
        # Given
        fixture = require_object(
            self,
            load_json(FIXTURES_DIR / "agent_draft_valid.json"),
            "agent_draft_valid fixture",
        )

        # When
        drafts = require_sequence(self, fixture["drafts"], "drafts")

        # Then
        self.assertEqual(
            {("EvaluatorAgent", "feedback"), ("PlannerAgent", "coverage_plan")},
            {
                (
                    require_string(self, require_object(self, draft, "draft")["agent_id"], "agent_id"),
                    require_string(self, require_object(self, draft, "draft")["output_type"], "output_type"),
                )
                for draft in drafts
            },
        )
        for draft in drafts:
            self.assertEqual([], validate_agent_draft(draft))


class AgentDraftInvalidFixtureTests(unittest.TestCase):
    def test_invalid_fixtures_when_validated(self) -> None:
        # Given
        fixture = require_object(
            self,
            load_json(FIXTURES_DIR / "agent_draft_invalid.json"),
            "agent_draft_invalid fixture",
        )

        # When
        cases = require_sequence(self, fixture["cases"], "cases")

        # Then
        self.assertGreaterEqual(len(cases), 4)
        for case in cases:
            case_data = require_object(self, case, "case")
            errors = validate_agent_draft(case_data["data"])
            expected_error = require_string(self, case_data["expected_error"], "expected_error")
            self.assertTrue(
                any(expected_error in error for error in errors),
                msg=f"{case_data['name']} errors were {errors}",
            )


if __name__ == "__main__":
    unittest.main()
