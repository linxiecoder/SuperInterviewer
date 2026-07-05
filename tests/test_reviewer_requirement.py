from __future__ import annotations

import ast
import unittest
from pathlib import Path
from typing import Final

from superinterviewer.skills.reviewer_requirement import ReviewerRequirementRegistry, UnknownOutputTypeError
from tests.test_skill_contract import JsonObject, JsonValue, load_json, require_object, require_string


ROOT: Final = Path(__file__).resolve().parents[1]
REQUIREMENTS_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements"
CASES_DIR: Final = REQUIREMENTS_DIR / "cases"
SKILLS_DIR: Final = ROOT / "superinterviewer" / "skills"

EXPECTED_REQUIREMENTS: Final[dict[str, tuple[bool | str, tuple[str, ...]]]] = {
    "question": (True, ("无考点归属", "无出题理由", "主动引用故事库")),
    "feedback": (True, ("无证据引用", "岗位范围外评分", "保存隐藏思维链")),
    "conflict": (True, ("无冲突证据", "处理选项无影响说明", "绕过 `blocking_issue`")),
    "next_actions": (True, ("与当前 `lifecycle_state` 不匹配",)),
    "report": (True, ("存在未解决事实冲突", "无来源追溯", "样本不足未标记")),
    "story_card": (True, ("未标记 `unreviewed`", "无来源会话和题号", "事实冲突未处理")),
    "tool_result": ("条件需要", ("影响 state", "包含隐私正文", "缺少 `source_refs`")),
}
CASE_FILES: Final[dict[str, tuple[str, str]]] = {
    "question": ("question_pass.json", "question_block_no_coverage.json"),
    "feedback": ("feedback_pass.json", "feedback_block_no_evidence.json"),
    "conflict": ("conflict_pass.json", "conflict_block_no_evidence.json"),
    "next_actions": ("next_actions_pass.json", "next_actions_block_state_mismatch.json"),
    "report": ("report_pass.json", "report_block_unresolved_conflict.json"),
    "story_card": ("story_card_pass.json", "story_card_block_missing_unreviewed_flag.json"),
    "tool_result": ("tool_result_pass.json", "tool_result_block_missing_source_refs.json"),
}
POLICY_CHECK_KEYS: Final = {
    "schema_valid",
    "source_refs_valid",
    "privacy_valid",
    "state_valid",
    "domain_scope_valid",
    "no_hidden_chain_of_thought",
}
REVIEW_CONTEXT_KEYS: Final = {"validated_draft", "context_pack", "skill_contract", "policy_checks"}
OPTIONAL_REVIEW_CONTEXT_KEYS: Final = {"current_session_state"}


class ReviewerRequirementRegistryTests(unittest.TestCase):
    def test_get_when_output_type_known_returns_declarative_conditions(self) -> None:
        # Given
        registry = ReviewerRequirementRegistry(REQUIREMENTS_DIR)

        # When / Then
        for output_type, (requires_reviewer, blocking_conditions) in EXPECTED_REQUIREMENTS.items():
            with self.subTest(output_type=output_type):
                requirement = registry.get(output_type)

                self.assertEqual(output_type, requirement.output_type)
                self.assertEqual(requires_reviewer, requirement.requires_reviewer)
                self.assertEqual(blocking_conditions, requirement.blocking_conditions)

    def test_get_when_output_type_unknown_raises_explicit_error(self) -> None:
        # Given
        registry = ReviewerRequirementRegistry(REQUIREMENTS_DIR)

        # When / Then
        with self.assertRaises(UnknownOutputTypeError) as context:
            registry.get("unsupported_output")
        self.assertEqual("unsupported_output", context.exception.output_type)


class ReviewerRequirementCaseFixtureTests(unittest.TestCase):
    def test_case_fixtures_when_loaded_cover_pass_and_blocking_candidates(self) -> None:
        # Given
        registry = ReviewerRequirementRegistry(REQUIREMENTS_DIR)

        # When / Then
        for output_type, (pass_case_name, block_case_name) in CASE_FILES.items():
            with self.subTest(output_type=output_type, case="pass"):
                pass_case = _case_fixture(pass_case_name)
                self.assertEqual(output_type, pass_case["output_type"])
                self.assertEqual("accepted_candidate", pass_case["case_type"])
                self.assertIsNone(pass_case["triggered_blocking_condition"])
                self.assertTrue(all(_policy_checks(pass_case).values()))
                self.assertLessEqual(REVIEW_CONTEXT_KEYS, set(_review_context(pass_case)))
                self.assertLessEqual(set(_review_context(pass_case)), REVIEW_CONTEXT_KEYS | OPTIONAL_REVIEW_CONTEXT_KEYS)

            with self.subTest(output_type=output_type, case="blocking"):
                block_case = _case_fixture(block_case_name)
                requirement = registry.get(output_type)
                triggered_condition = require_string(
                    self,
                    block_case["triggered_blocking_condition"],
                    "triggered_blocking_condition",
                )

                self.assertEqual(output_type, block_case["output_type"])
                self.assertEqual("blocking_error_candidate", block_case["case_type"])
                self.assertIn(triggered_condition, requirement.blocking_conditions)
                if triggered_condition != "与当前 `lifecycle_state` 不匹配":
                    self.assertIn(False, _policy_checks(block_case).values())
                self.assertLessEqual(REVIEW_CONTEXT_KEYS, set(_review_context(block_case)))
                self.assertLessEqual(set(_review_context(block_case)), REVIEW_CONTEXT_KEYS | OPTIONAL_REVIEW_CONTEXT_KEYS)


class ReviewerRequirementImportBoundaryTests(unittest.TestCase):
    def test_reviewer_requirement_module_does_not_import_runtime_storage_or_tools(self) -> None:
        # Given
        forbidden_roots = {"superinterviewer.runtime", "superinterviewer.storage", "superinterviewer.tools"}
        path = SKILLS_DIR / "reviewer_requirement.py"

        # When
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        imported_modules: list[str] = []
        for node in ast.walk(tree):
            match node:  # noqa: MATCH_OK - AST sweep intentionally ignores unrelated node kinds.
                case ast.Import(names=names):
                    imported_modules.extend(alias.name for alias in names)
                case ast.ImportFrom(module=str() as module):
                    imported_modules.append(module)
                case _:
                    continue

        # Then
        self.assertEqual(
            [],
            [module for module in imported_modules if any(module.startswith(root) for root in forbidden_roots)],
        )


def _case_fixture(name: str) -> JsonObject:
    return require_object(unittest.TestCase(), load_json(CASES_DIR / name), name)


def _review_context(case: JsonObject) -> JsonObject:
    return require_object(unittest.TestCase(), case["review_context"], "review_context")


def _policy_checks(case: JsonObject) -> dict[str, bool]:
    checks = require_object(unittest.TestCase(), _review_context(case)["policy_checks"], "policy_checks")
    result: dict[str, bool] = {}
    for key in POLICY_CHECK_KEYS:
        result[key] = _require_bool(checks[key], f"policy_checks.{key}")
    return result


def _require_bool(value: JsonValue, label: str) -> bool:
    match value:  # noqa: MATCH_OK - test JSON helper accepts malformed values.
        case bool() as flag:
            return flag
        case unreachable:
            raise AssertionError(f"{label} must be boolean, got {type(unreachable).__name__}")


if __name__ == "__main__":
    unittest.main()
