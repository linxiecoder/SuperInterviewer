from __future__ import annotations

import ast
import copy
import json
import unittest
from pathlib import Path
from types import NoneType
from typing import Final, TypeAlias

from superinterviewer.contracts.review_result_validate import POLICY_CHECK_FIELDS, validate_review_result

JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

ROOT: Final = Path(__file__).resolve().parents[1]
CASES_DIR: Final = ROOT / "superinterviewer" / "skills" / "fixtures" / "reviewer_requirements" / "cases"
REVIEWER_PATH: Final = ROOT / "superinterviewer" / "agents" / "reviewer.py"
CASE_FILES: Final = {
    "question": ("question_pass.json", "question_block_no_coverage.json"),
    "feedback": ("feedback_pass.json", "feedback_block_no_evidence.json"),
    "conflict": ("conflict_pass.json", "conflict_block_no_evidence.json"),
    "next_actions": ("next_actions_pass.json", "next_actions_block_state_mismatch.json"),
    "report": ("report_pass.json", "report_block_unresolved_conflict.json"),
    "story_card": ("story_card_pass.json", "story_card_block_missing_unreviewed_flag.json"),
}


def load_case(name: str) -> JsonObject:
    with (CASES_DIR / name).open("r", encoding="utf-8") as handle:
        return require_object(json.load(handle), name)


def require_object(value: JsonValue, label: str) -> JsonObject:
    match value:  # noqa: MATCH_OK - test JSON helper accepts malformed values.
        case dict() as data:
            return data
        case unexpected:
            raise AssertionError(f"{label} must be an object, got {type(unexpected).__name__}")


def require_string(value: JsonValue, label: str) -> str:
    match value:  # noqa: MATCH_OK - test JSON helper accepts malformed values.
        case str() as text:
            return text
        case unexpected:
            raise AssertionError(f"{label} must be a string, got {type(unexpected).__name__}")


def review_context(case: JsonObject) -> JsonObject:
    return require_object(case["review_context"], "review_context")


def draft_from_case(case: JsonObject) -> JsonObject:
    context = review_context(case)
    validated = require_object(context["validated_draft"], "validated_draft")
    content = require_object(validated["content"], "content")
    return {
        "schema_version": "agent_draft.v1",
        "draft_id": f"draft_{require_string(case['output_type'], 'output_type')}",
        "task_id": f"task_{require_string(case['output_type'], 'output_type')}",
        "session_id": "session_001",
        "agent_id": "ReviewerFixtureAgent",
        "skill_id": "review_contract_v1",
        "output_type": require_string(case["output_type"], "output_type"),
        "content": content,
        "source_refs": content.get("source_refs", []),
        "confidence": "medium",
        "warnings": [],
        "audit_summary": "fixture draft summary",
        "created_at": "2026-07-05T16:49:00+08:00",
    }


def clone_object(value: JsonObject) -> JsonObject:
    result: JsonValue = copy.deepcopy(value)
    return require_object(result, "clone")


class ReviewerAgentFakeHarnessTests(unittest.TestCase):
    def test_review_when_fixture_cases_are_used_returns_expected_decisions(self) -> None:
        # Given
        from superinterviewer.agents.reviewer import ReviewerHarness
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        harness: ReviewerHarness = ReviewerAgentFakeHarness()

        # When / Then
        for output_type, (pass_name, block_name) in CASE_FILES.items():
            with self.subTest(output_type=output_type, case="pass"):
                accepted_case = load_case(pass_name)
                accepted = harness.review(
                    draft_from_case(accepted_case),
                    review_context(accepted_case),
                    require_object(review_context(accepted_case)["skill_contract"], "skill_contract"),
                )

                self.assertEqual("accepted", accepted["decision"])
                self.assertIsInstance(accepted["accepted_draft_hash"], str)
                self.assertEqual([], validate_review_result(accepted))
                self.assertEqual(POLICY_CHECK_FIELDS, set(require_object(accepted["policy_checks"], "policy_checks")))

            with self.subTest(output_type=output_type, case="blocking"):
                blocked_case = load_case(block_name)
                blocked = harness.review(
                    draft_from_case(blocked_case),
                    review_context(blocked_case),
                    require_object(review_context(blocked_case)["skill_contract"], "skill_contract"),
                )

                self.assertEqual("blocking_error", blocked["decision"])
                self.assertIn(require_string(blocked_case["triggered_blocking_condition"], "trigger"), str(blocked["issues"]))
                self.assertIsNone(blocked["accepted_draft_hash"])
                self.assertEqual([], validate_review_result(blocked))

    def test_review_when_schema_policy_failed_without_semantic_block_returns_retryable_error(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("question_pass.json")
        context = dict(review_context(case))
        context["policy_checks"] = {
            "schema_valid": False,
            "source_refs_valid": True,
            "privacy_valid": True,
            "state_valid": True,
            "domain_scope_valid": True,
            "no_hidden_chain_of_thought": True,
        }

        # When
        result = ReviewerAgentFakeHarness().review(draft_from_case(case), context, {})

        # Then
        self.assertEqual("retryable_error", result["decision"])
        self.assertIsNone(result["accepted_draft_hash"])
        self.assertEqual([], validate_review_result(result))

    def test_feedback_when_comments_are_missing_blocks_even_with_source_refs(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("feedback_pass.json")
        context = dict(review_context(case))
        validated = dict(require_object(context["validated_draft"], "validated_draft"))
        content = dict(require_object(validated["content"], "content"))
        content.pop("evidence_based_comments", None)
        validated["content"] = content
        context["validated_draft"] = validated
        draft = draft_from_case(case)
        draft["content"] = content

        # When
        result = ReviewerAgentFakeHarness().review(draft, context, {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("无证据引用", str(result["issues"]))
        self.assertEqual([], validate_review_result(result))

    def test_next_actions_when_state_policy_fails_without_lifecycle_mismatch_does_not_report_mismatch(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("next_actions_pass.json")
        context = dict(review_context(case))
        context["current_session_state"] = {"lifecycle_state": "in_progress"}
        context["policy_checks"] = {
            "schema_valid": True,
            "source_refs_valid": True,
            "privacy_valid": True,
            "state_valid": False,
            "domain_scope_valid": True,
            "no_hidden_chain_of_thought": True,
        }

        # When
        result = ReviewerAgentFakeHarness().review(draft_from_case(case), context, {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertNotIn("与当前 `lifecycle_state` 不匹配", str(result["issues"]))
        self.assertIn("policy_checks 未通过", str(result["issues"]))
        self.assertEqual([], validate_review_result(result))

    def test_feedback_pass_fixture_binds_each_comment_to_source_refs(self) -> None:
        # Given
        case = load_case("feedback_pass.json")
        content = require_object(
            require_object(review_context(case)["validated_draft"], "validated_draft")["content"],
            "content",
        )

        # When / Then
        match content.get("evidence_based_comments"):  # noqa: MATCH_OK - test JSON helper accepts malformed values.
            case list() as comments:
                self.assertGreater(len(comments), 0)
                for comment in comments:
                    comment_data = require_object(comment, "comment")
                    match comment_data.get("source_refs"):  # noqa: MATCH_OK - test JSON helper accepts malformed values.
                        case list() as refs:
                            self.assertGreater(len(refs), 0)
                        case unexpected:
                            self.fail(f"comment.source_refs must be a list, got {type(unexpected).__name__}")
            case unexpected:
                self.fail(f"evidence_based_comments must be a list, got {type(unexpected).__name__}")

    def test_report_when_blocking_issue_present_blocks_without_unresolved_conflict_content(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("report_pass.json")
        context = clone_object(review_context(case))
        context["current_session_state"] = {"blocking_issue": "fact_conflict"}

        # When
        result = ReviewerAgentFakeHarness().review(draft_from_case(case), context, {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("存在未解决事实冲突", str(result["issues"]))
        self.assertFalse(require_object(result["policy_checks"], "policy_checks")["state_valid"])
        self.assertEqual([], validate_review_result(result))

    def test_report_when_question_answer_count_is_bool_does_not_treat_bool_as_sample_count(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("report_pass.json")
        context = clone_object(review_context(case))
        content = require_object(require_object(context["validated_draft"], "validated_draft")["content"], "content")
        content["sample_size_marked"] = False
        context["question_answer_count"] = True
        draft = draft_from_case(case)
        draft["content"] = content

        # When
        result = ReviewerAgentFakeHarness().review(draft, context, {})

        # Then
        self.assertEqual("accepted", result["decision"])
        self.assertNotIn("样本不足未标记", str(result["issues"]))
        self.assertEqual([], validate_review_result(result))

    def test_conflict_when_resolution_options_are_empty_blocks_as_missing_impact(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("conflict_pass.json")
        context = clone_object(review_context(case))
        content = require_object(require_object(context["validated_draft"], "validated_draft")["content"], "content")
        content["resolution_options"] = []
        draft = draft_from_case(case)
        draft["content"] = content

        # When
        result = ReviewerAgentFakeHarness().review(draft, context, {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("处理选项无影响说明", str(result["issues"]))
        self.assertEqual([], validate_review_result(result))

    def test_review_when_draft_identity_is_missing_blocks_without_silent_default(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("question_pass.json")
        draft = draft_from_case(case)
        del draft["draft_id"]

        # When
        result = ReviewerAgentFakeHarness().review(draft, review_context(case), {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("draft 缺少必需标识", str(result["issues"]))
        self.assertEqual([], validate_review_result(result))

    def test_blocking_review_with_schema_mismatch_keeps_schema_required_change(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("question_block_no_coverage.json")
        context = clone_object(review_context(case))
        require_object(context["policy_checks"], "policy_checks")["schema_valid"] = False

        # When
        result = ReviewerAgentFakeHarness().review(draft_from_case(case), context, {})

        # Then
        required_changes = str(result["required_changes"])
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("重新生成符合 Skill output_schema 的 content", required_changes)
        self.assertIn("修正审查阻塞条件：无考点归属", required_changes)
        self.assertEqual([], validate_review_result(result))

    def test_non_feedback_hidden_chain_marker_blocks_with_specific_issue(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("question_pass.json")
        draft = draft_from_case(case)
        draft["audit_summary"] = "我的推理过程是：不应保存"

        # When
        result = ReviewerAgentFakeHarness().review(draft, review_context(case), {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("保存隐藏思维链", str(result["issues"]))
        self.assertFalse(require_object(result["policy_checks"], "policy_checks")["no_hidden_chain_of_thought"])
        self.assertEqual([], validate_review_result(result))

    def test_review_when_forbidden_or_hidden_fields_exist_blocks_without_echoing_hidden_text(self) -> None:
        # Given
        from tests.support.agents.reviewer import ReviewerAgentFakeHarness

        case = load_case("feedback_pass.json")
        draft = draft_from_case(case)
        draft["next_state"] = "completed"
        draft["audit_summary"] = "我的推理过程是：不应回显"

        # When
        result = ReviewerAgentFakeHarness().review(draft, review_context(case), {})

        # Then
        self.assertEqual("blocking_error", result["decision"])
        self.assertIn("draft 含禁用字段", str(result["issues"]))
        self.assertNotIn("我的推理过程是", str(result))
        self.assertEqual([], validate_review_result(result))

    def test_reviewer_agent_does_not_import_runtime_storage_or_tools(self) -> None:
        # Given
        forbidden_roots = {"superinterviewer.runtime", "superinterviewer.storage", "superinterviewer.tools"}

        # When
        tree = ast.parse(REVIEWER_PATH.read_text(encoding="utf-8"), filename=str(REVIEWER_PATH))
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
        self.assertEqual([], [module for module in imported_modules if any(module.startswith(root) for root in forbidden_roots)])


if __name__ == "__main__":
    unittest.main()
