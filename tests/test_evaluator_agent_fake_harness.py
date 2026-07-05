from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.evaluator_agent import EvaluatorAgentFakeHarness
from superinterviewer.agents.harness import AgentHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {
    "coverage_status_update",
    "next_state",
    "state_change",
    "transition",
    "commit_intent",
    "event_type",
}
CHAIN_OF_THOUGHT_MARKERS = ("首先", "然后", "我认为", "我的推理是")


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_feedback_001"
    session_id: str = "session_001"
    agent_id: str = "EvaluatorAgent"
    skill_id: str = "backend_feedback_v1"
    output_type: str = "feedback"
    retry_count: int = 0


def source_ref(source_id: str, source_type: str) -> SourceRef:
    return SourceRef(
        source_type=source_type,
        source_id=source_id,
        path=f"sessions/session_001/{source_id}.json",
        span=SourceSpan(start=1, end=8),
        summary=f"{source_type} fragment",
    )


def memory_fact(fact_id: str, fact_type: str, source_ref: SourceRef | None = None) -> MemoryFact:
    return MemoryFact(
        fact_id=fact_id,
        fact_type=fact_type,
        text=f"{fact_type} fact",
        source_refs=() if source_ref is None else (source_ref,),
        privacy_class="private",
    )


def context_pack(*facts: MemoryFact, refs: tuple[SourceRef, ...] = ()) -> ContextPack:
    all_refs = refs or tuple(ref for fact in facts for ref in fact.source_refs)
    return ContextPack(
        task_type=ContextTaskType.FEEDBACK,
        facts=facts,
        source_refs=all_refs,
        scope_summary="session_id=session_001; current_question_id=question_001; current_answer_id=answer_001",
    )


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "backend_feedback_v1"}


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
            for child in data.values():
                assert_no_forbidden_keys(test, child)
        case list() as items:
            for item in items:
                assert_no_forbidden_keys(test, item)
        case None | bool() | int() | float() | str():
            return
        case unreachable:
            assert_never(unreachable)


def assert_no_chain_of_thought_text(test: unittest.TestCase, value: JsonValue) -> None:
    match value:
        case dict() as data:
            for child in data.values():
                assert_no_chain_of_thought_text(test, child)
        case list() as items:
            for item in items:
                assert_no_chain_of_thought_text(test, item)
        case str() as text:
            for marker in CHAIN_OF_THOUGHT_MARKERS:
                test.assertNotIn(marker, text)
        case None | bool() | int() | float():
            return
        case unreachable:
            assert_never(unreachable)


class EvaluatorAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_feedback_draft_with_evidence_bound_comments(self) -> None:
        # Given
        harness: AgentHarness = EvaluatorAgentFakeHarness()
        question = source_ref("question_001", "question")
        answer = source_ref("answer_001", "answer")
        coverage = source_ref("coverage_database_storage", "question")
        context = context_pack(
            memory_fact("question_001", "question", question),
            memory_fact("answer_001", "answer", answer),
            memory_fact("coverage_database_storage", "coverage", coverage),
        )

        # When
        first = harness.run(FakeAgentTask(), context, skill_contract())
        second = harness.run(FakeAgentTask(), context, skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("EvaluatorAgent", first["agent_id"])
        self.assertEqual("feedback", first["output_type"])
        self.assertEqual("task_feedback_001", first["task_id"])
        self.assertEqual("session_001", first["session_id"])
        self.assertEqual("backend_feedback_v1", first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertEqual("medium", first["confidence"])
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        self.assertEqual("question_001", content["question_id"])
        self.assertEqual("coverage_database_storage", content["coverage_id"])
        self.assertIn("score", content)
        self.assertIn("后端", str(content["score"]))
        self.assertGreaterEqual(len(list_field(content, "evidence_based_comments")), 1)
        self.assertGreaterEqual(len(list_field(content, "improvement_suggestions")), 1)
        self.assertIn("weak_points", content)

        source_refs = list_field(first, "source_refs")
        content_source_refs = list_field(content, "source_refs")
        self.assertIn("answer_001", str(source_refs))
        self.assertIn("answer_001", str(content_source_refs))
        for comment in list_field(content, "evidence_based_comments"):
            comment_object = object_field({"comment": comment}, "comment")
            self.assertIn("answer_001", str(comment_object["comment"]))
            self.assertIn("answer_001", str(list_field(comment_object, "source_ref_ids")))

        self.assertIn("占位评分", str(first["audit_summary"]))
        self.assertIn("未调用真实模型评分", str(first["audit_summary"]))
        assert_no_forbidden_keys(self, first)
        assert_no_chain_of_thought_text(self, first)

    def test_run_uses_placeholders_and_warnings_when_context_lacks_refs(self) -> None:
        # Given
        harness = EvaluatorAgentFakeHarness()

        # When
        draft = harness.run(FakeAgentTask(), context_pack(), skill_contract())

        # Then
        content = object_field(draft, "content")
        self.assertEqual("question_placeholder", content["question_id"])
        self.assertEqual("coverage_placeholder", content["coverage_id"])
        self.assertIn("answer_placeholder", str(list_field(draft, "source_refs")))
        self.assertIn("answer_placeholder", str(list_field(content, "source_refs")))
        self.assertIn("ContextPack 未提供当前回答片段 ID", str(list_field(draft, "warnings")))
        for comment in list_field(content, "evidence_based_comments"):
            comment_object = object_field({"comment": comment}, "comment")
            self.assertIn("answer_placeholder", str(comment_object["comment"]))
            self.assertIn("answer_placeholder", str(list_field(comment_object, "source_ref_ids")))
        assert_no_forbidden_keys(self, draft)
        assert_no_chain_of_thought_text(self, draft)

    def test_run_does_not_treat_coverage_ref_as_question_when_question_is_missing(self) -> None:
        # Given
        harness = EvaluatorAgentFakeHarness()
        coverage = source_ref("coverage_database_storage", "question")

        # When
        draft = harness.run(
            FakeAgentTask(),
            context_pack(memory_fact("coverage_database_storage", "coverage", coverage)),
            skill_contract(),
        )

        # Then
        content = object_field(draft, "content")
        self.assertEqual("question_placeholder", content["question_id"])
        self.assertEqual("coverage_database_storage", content["coverage_id"])
        self.assertIn("ContextPack 未提供当前题目片段 ID", str(list_field(draft, "warnings")))

    def test_agents_do_not_import_storage_tools_or_runtime_implementations(self) -> None:
        # Given
        sources = (
            Path("superinterviewer/agents/harness.py").read_text(encoding="utf-8"),
            Path("superinterviewer/agents/evaluator_agent.py").read_text(encoding="utf-8"),
        )

        # When / Then
        for source in sources:
            self.assertNotIn("superinterviewer.storage", source)
            self.assertNotIn("superinterviewer.tools", source)
            self.assertNotIn("superinterviewer.runtime", source)


if __name__ == "__main__":
    unittest.main()
