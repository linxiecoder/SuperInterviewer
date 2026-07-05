from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TypeAlias, assert_never

from superinterviewer.agents.harness import AgentHarness
from superinterviewer.agents.writer_agent import WriterAgentFakeHarness
from superinterviewer.context import ContextPack, MemoryFact, SourceRef, SourceSpan
from superinterviewer.context.context_pack_builder import ContextTaskType


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
FORBIDDEN_FIELDS = {"next_state", "state_change", "transition", "commit_intent", "event_type"}


@dataclass(frozen=True, slots=True)
class FakeAgentTask:
    task_id: str = "task_question_001"
    session_id: str = "session_001"
    agent_id: str = "WriterAgent"
    skill_id: str = "question_generation_v1"
    output_type: str = "question"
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
        task_type=ContextTaskType.QUESTION,
        facts=facts,
        source_refs=all_refs,
        scope_summary="session_id=session_001; current_question_id=question_001; current_answer_id=answer_001",
    )


def skill_contract() -> dict[str, JsonValue]:
    return {"skill_id": "question_generation_v1"}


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


class WriterAgentFakeHarnessTests(unittest.TestCase):
    def test_run_returns_initial_question_with_coverage_and_no_story_refs(self) -> None:
        # Given
        harness: AgentHarness = WriterAgentFakeHarness()
        task = FakeAgentTask()
        coverage = source_ref("coverage_database_storage", "question")
        resume = source_ref("resume_fragment_001", "resume")
        job = source_ref("job_fragment_001", "job")
        context = context_pack(
            memory_fact("coverage_database_storage", "coverage", coverage),
            memory_fact("resume_fact_001", "resume", resume),
            memory_fact("job_fact_001", "job", job),
        )

        # When
        first = harness.run(task, context, skill_contract())
        second = harness.run(task, context, skill_contract())

        # Then
        self.assertEqual("agent_draft.v1", first["schema_version"])
        self.assertEqual("WriterAgent", first["agent_id"])
        self.assertEqual("question", first["output_type"])
        self.assertEqual(task.task_id, first["task_id"])
        self.assertEqual(task.session_id, first["session_id"])
        self.assertEqual(task.skill_id, first["skill_id"])
        self.assertNotEqual(first["draft_id"], second["draft_id"])
        self.assertEqual("medium", first["confidence"])
        datetime.fromisoformat(str(first["created_at"]))

        content = object_field(first, "content")
        self.assertEqual("initial", content["question_mode"])
        self.assertEqual("coverage_database_storage", content["coverage_id"])
        self.assertIn("数据库与存储", str(content["question_text"]))
        self.assertNotIn("以及", str(content["question_text"]))
        self.assertIn("fake harness 占位理由", str(content["rationale"]))
        self.assertLess(len(str(content["reference_answer_draft"])), 80)
        self.assertNotIn("story_card", str(list_field(content, "source_refs")))
        self.assertNotIn("story_card", str(list_field(first, "source_refs")))
        self.assertEqual([], list_field(first, "warnings"))
        assert_no_forbidden_keys(self, first)

    def test_run_returns_follow_up_question_bound_to_current_answer(self) -> None:
        # Given
        harness = WriterAgentFakeHarness()
        question = source_ref("question_001", "question")
        answer = source_ref("answer_001", "answer")
        context = context_pack(
            memory_fact("question_001", "question", question),
            memory_fact("coverage_concurrency_performance", "coverage", question),
            memory_fact("answer_001", "answer", answer),
        )

        # When
        draft = harness.run(FakeAgentTask(), context, skill_contract())

        # Then
        content = object_field(draft, "content")
        self.assertEqual("follow_up", content["question_mode"])
        self.assertEqual("coverage_concurrency_performance", content["coverage_id"])
        self.assertIn("边界情况", str(content["question_text"]))
        source_refs = list_field(content, "source_refs")
        self.assertIn("answer", str(source_refs))
        self.assertIn("answer_001", str(source_refs))
        self.assertNotIn("story_card", str(source_refs))
        assert_no_forbidden_keys(self, draft)

    def test_run_warns_and_uses_placeholders_when_context_lacks_coverage_and_answer(self) -> None:
        # Given
        harness = WriterAgentFakeHarness()

        # When
        initial = harness.run(FakeAgentTask(), context_pack(), skill_contract())
        follow_up = harness.run(
            FakeAgentTask(),
            context_pack(memory_fact("answer_fact_without_ref", "answer")),
            skill_contract(),
        )

        # Then
        self.assertEqual("coverage_placeholder", object_field(initial, "content")["coverage_id"])
        self.assertIn("ContextPack 未提供考点 ID", str(list_field(initial, "warnings")))
        follow_up_content = object_field(follow_up, "content")
        self.assertEqual("coverage_placeholder", follow_up_content["coverage_id"])
        self.assertIn("answer_placeholder", str(list_field(follow_up_content, "source_refs")))
        self.assertIn("ContextPack 未提供当前回答片段 ID", str(list_field(follow_up, "warnings")))

    def test_agents_do_not_import_storage_tools_or_runtime_implementations(self) -> None:
        # Given
        sources = (
            Path("superinterviewer/agents/harness.py").read_text(encoding="utf-8"),
            Path("superinterviewer/agents/writer_agent.py").read_text(encoding="utf-8"),
        )

        # When / Then
        for source in sources:
            self.assertNotIn("superinterviewer.storage", source)
            self.assertNotIn("superinterviewer.tools", source)
            self.assertNotIn("superinterviewer.runtime", source)


if __name__ == "__main__":
    unittest.main()
