from __future__ import annotations

import ast
import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.harness import AgentHarness
from superinterviewer.agents.reviewer import ReviewerAgentFakeHarness
from superinterviewer.agents.story_agent import StoryAgentFakeHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType

JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {"next_state", "state_change", "transition", "commit_intent", "event_type"}
FORBIDDEN_INTENT_FIELDS = {"question_generation_intent", "scoring_intent", "use_for_question", "use_for_scoring"}
STORY_AGENT_PATH = Path("superinterviewer/agents/story_agent.py")


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_story_card_001"
    session_id: str = "session_001"
    agent_id: str = "StoryAgent"
    skill_id: str = "story_card_v1"
    output_type: str = "story_card"
    retry_count: int = 0


def source_ref(source_id: str, source_type: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=f"{source_type} fragment",
    )


def memory_fact(fact_id: str, fact_type: str, *refs: SourceRef, text: str = "") -> MemoryFact:
    return MemoryFact(
        fact_id=fact_id,
        fact_type=fact_type,
        text=text or f"{fact_type} fact",
        source_refs=refs,
        privacy_class="private",
    )


def context_pack(*facts: MemoryFact) -> ContextPack:
    return ContextPack(
        task_type=ContextTaskType.STORY_CARD,
        facts=facts,
        source_refs=tuple(ref for fact in facts for ref in fact.source_refs),
        scope_summary="session_id=session_001; lifecycle_state=completed; blocking_issue=null",
        default_review_status="unreviewed",
    )


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "story_card_v1"}


def story_context() -> ContextPack:
    session = source_ref("session_001", "session")
    question = source_ref("question_001", "question")
    feedback = source_ref("feedback_001", "feedback")
    report = source_ref("report_candidate_001", "report")
    return context_pack(
        memory_fact("session_001", "session_fact", session, text="候选人主导过订单系统拆分。"),
        memory_fact("question_001", "question", question, text="请讲一个复杂系统拆分案例。"),
        memory_fact("feedback_001", "feedback", feedback, text="回答覆盖了数据库与并发考点。"),
        memory_fact("report_candidate_001", "report_candidate", report, text="可沉淀为系统拆分故事卡片。"),
        memory_fact("coverage_database_storage", "coverage", source_ref("coverage_database_storage", "feedback")),
    )


def object_field(data: dict[str, JsonValue], field: str) -> dict[str, JsonValue]:
    match data.get(field):
        case dict() as child:
            return child
        case None | bool() | int() | float() | str() | list() as unexpected:
            raise AssertionError(f"{field} must be an object: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def list_field(data: dict[str, JsonValue], field: str) -> list[JsonValue]:
    match data.get(field):
        case list() as items:
            return items
        case None | bool() | int() | float() | str() | dict() as unexpected:
            raise AssertionError(f"{field} must be a list: {unexpected!r}")
        case unreachable:
            assert_never(unreachable)


def assert_no_forbidden_keys(test: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            test.assertTrue(FORBIDDEN_FIELDS.isdisjoint(data))
            test.assertTrue(FORBIDDEN_INTENT_FIELDS.isdisjoint(data))
            for child in data.values():
                assert_no_forbidden_keys(test, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_keys(test, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


class StoryAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_unreviewed_story_card_with_required_source_shape_and_reviewer_accepted(self) -> None:
        # Given
        harness: AgentHarness = StoryAgentFakeHarness()

        # When
        first = harness.run(FakeAgentTask(), story_context(), skill_contract())
        second = harness.run(FakeAgentTask(), story_context(), skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("StoryAgent", first["agent_id"])
        self.assertEqual("story_card", first["output_type"])
        self.assertEqual("task_story_card_001", first["task_id"])
        self.assertEqual("session_001", first["session_id"])
        self.assertEqual("story_card_v1", first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertEqual("medium", first["confidence"])
        self.assertIn("fake harness", str(first["audit_summary"]))
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        self.assertEqual(True, content["unreviewed"])
        self.assertEqual("unreviewed", content["review_status"])
        self.assertEqual("session_001", content["source_session_id"])
        self.assertEqual("question_001", content["source_question_id"])
        self.assertIn("question_001", list_field(content, "source_question_ids"))
        self.assertEqual("resolved_or_none", content["conflict_status"])
        self.assertIn("merge_suggestion", content)
        self.assertIsNone(content["merge_suggestion"])
        self.assertIn("订单系统拆分", str(content["project_context"]))
        self.assertIn("系统拆分", str(content["theme"]))
        self.assertEqual("coverage_database_storage", content["primary_coverage_id"])
        self.assertIn("secondary_coverage_ids", content)
        self.assertGreaterEqual(len(list_field(content, "source_refs")), 1)
        self.assertGreaterEqual(len(list_field(first, "source_refs")), 1)

        review = ReviewerAgentFakeHarness().review(
            first,
            {
                "validated_draft": {"output_type": "story_card", "content": content},
                "current_session_state": {"blocking_issue": None},
                "policy_checks": {
                    "schema_valid": True,
                    "source_refs_valid": True,
                    "privacy_valid": True,
                    "state_valid": True,
                    "domain_scope_valid": True,
                    "no_hidden_chain_of_thought": True,
                },
            },
            {"skill_id": "review_contract_v1"},
        )
        self.assertEqual("accepted", review["decision"])
        assert_no_forbidden_keys(self, first)

    def test_run_uses_placeholders_and_warnings_when_context_lacks_source_refs(self) -> None:
        # Given
        harness = StoryAgentFakeHarness()

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), skill_contract())

        # Then
        content = object_field(draft, "content")
        self.assertEqual(True, content["unreviewed"])
        self.assertEqual("session_placeholder", content["source_session_id"])
        self.assertIn("question_placeholder", list_field(content, "source_question_ids"))
        self.assertIn("ContextPack 未提供来源会话 ID", str(list_field(draft, "warnings")))
        self.assertIn("ContextPack 未提供来源题号", str(list_field(draft, "warnings")))
        assert_no_forbidden_keys(self, draft)

    def test_story_agent_has_no_forbidden_imports_or_side_effect_calls(self) -> None:
        # Given
        forbidden_roots = {"superinterviewer.runtime", "superinterviewer.storage", "superinterviewer.tools"}

        # When
        source = STORY_AGENT_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(STORY_AGENT_PATH))
        imported_modules: list[str] = []
        called_names: list[str] = []
        for node in ast.walk(tree):
            match node:
                case ast.Import(names=names):
                    imported_modules.extend(alias.name for alias in names)
                case ast.ImportFrom(module=str() as module):
                    imported_modules.append(module)
                case ast.Call(func=ast.Name(id=name)):
                    called_names.append(name)
                case ast.Call(func=ast.Attribute(attr=name)):
                    called_names.append(name)
                case _:
                    continue

        # Then
        self.assertEqual([], [module for module in imported_modules if any(module.startswith(root) for root in forbidden_roots)])
        self.assertNotIn("commit_domain_event", source)
        self.assertNotIn("story_library/cards", source)
        self.assertTrue({"open", "write", "write_text", "append_event"}.isdisjoint(called_names))
        self.assertNotIn('"unreviewed": False', source)
        self.assertNotIn('"review_status": "reviewed"', source)


if __name__ == "__main__":
    unittest.main()
